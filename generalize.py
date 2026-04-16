import pandas as pd
import os
import sys
import re

TARGET_INDEX = 4  # 0-based, 2nd bi-week


def load_rules(rules_csv_path):
    """Load rules from CSV and compile regex patterns."""
    df = pd.read_csv(rules_csv_path)
    rules = []
    for _, row in df.iterrows():
        rules.append({
            'rule_id'   : row['Rule_ID'],
            'rule_name' : row['Rule_Name'],
            'target'    : row['Target_Value'],
            'pre_re'    : re.compile(row['PRE_Regex']),
            'post_re'   : re.compile(row['POST_Regex']),
            'correction': row['Correction'],
        })
    return rules


def match_rule(parts, target_index, rules):
    pre_str  = '-'.join(parts[:target_index])
    post_str = '-'.join(parts[target_index + 1:])
    target   = parts[target_index]

    # ← ADD THIS
    print(f"Pattern : {'-'.join(parts)}")
    print(f"PRE     : '{pre_str}'")
    print(f"TARGET  : '{target}'")
    print(f"POST    : '{post_str}'")

    for rule in rules:
        if (target == rule['target'] and
            rule['pre_re'].match(pre_str) and
            rule['post_re'].match(post_str)):
            # ← AND THIS
            print(f"MATCHED : {rule['rule_name']}")
            print(f"PRE_RE  : {rule['pre_re'].pattern}")
            print(f"POST_RE : {rule['post_re'].pattern}")
            return rule['rule_name'], rule['correction']

    print("NO MATCH")
    return None, None


def generalize_fp(input_path, output_path, target_index, rules):
    if not os.path.exists(input_path):
        print(f"File {input_path} not found.")
        return

    df = pd.read_csv(input_path, thousands=',')
    df['pixel_count'] = df['pixel_count'].round().astype(int)
    results = []
    dropped = []

    for _, row in df.iterrows():
        p     = str(row['pattern']).strip()
        count = row['pixel_count']
        parts = p.split('-')

        if len(parts) < 10 or parts.count('ND') > 0:
            dropped.append({'Pattern': p, 'Pixel_Count': count, 'Reason': 'short_or_ND'})
            continue

        rule_name, correction = match_rule(parts, target_index, rules)

        if rule_name:
            results.append({
                'Pattern'            : p,
                'Pixel_Count'        : count,
                'Generalization_Case': rule_name,
                'Correction'         : correction,
            })
        else:
            dropped.append({'Pattern': p, 'Pixel_Count': count, 'Reason': 'no_rule_matched'})

    # Export matched
    gen_df = pd.DataFrame(results)
    if not gen_df.empty:
        gen_df.sort_values(by='Pixel_Count', ascending=False).to_csv(output_path, index=False)
        print(f"✅ Saved {len(gen_df)} rows to {output_path}")
    else:
        print("⚠ No matches found.")

    # Export dropped
    drop_df = pd.DataFrame(dropped)
    if not drop_df.empty:
        drop_path = output_path.replace('.csv', '_dropped.csv')
        drop_df.to_csv(drop_path, index=False)
        print(f"⚠  {len(drop_df)} rows dropped → {drop_path}")
        print(f"   Dropped pixel total: {drop_df['Pixel_Count'].sum()}")
        print(drop_df['Reason'].value_counts().to_string())




if __name__ == "__main__":
    input_file   = sys.argv[1] if len(sys.argv) > 1 else 'input/TP.csv'
    output_file  = sys.argv[2] if len(sys.argv) > 2 else 'output/TP_generalized.csv'
    target_index = int(sys.argv[3]) if len(sys.argv) > 3 else TARGET_INDEX
    rules_file   = sys.argv[4] if len(sys.argv) > 4 else 'generalization_rules.csv'
    rules        = load_rules(rules_file)
    generalize_fp(input_file, output_file, target_index, rules)

        # Temporary test — add at bottom before if __name__
    # test_parts = 'N-N-W-W-W-W-N-N-N-N'.split('-')
    # rules_test = load_rules('generalization_rules.csv')
    # print(match_rule(test_parts, 1, rules_test))

