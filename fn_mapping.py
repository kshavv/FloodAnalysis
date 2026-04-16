import pandas as pd
import os
import sys

FN_GENERALIZED = 'output/FN_generalized.csv'
TP_GENERALIZED = 'output/TP_generalized.csv'
TN_GENERALIZED = 'output/TN_generalized.csv'
FP_GENERALIZED = 'output/FP_generalized.csv'
OUTPUT_FILE    = 'output/FN_to_TP_mapping.csv'
FLIP_INDEX     = 4


def flip_pattern(pattern: str, index: int) -> str:
    """Flip N -> W at the given index. In FN, index 4 is always N."""
    parts = pattern.split('-')
    if index >= len(parts):
        return None
    if parts[index] != 'N':
        print(f"⚠ Unexpected value at index {index}: '{parts[index]}' in pattern: {pattern}")
        return None
    parts[index] = 'W'
    return '-'.join(parts)


def build_lookup(df):
    return {
        str(row['Pattern']).strip(): (row['Generalization_Case'], row['Pixel_Count'])
        for _, row in df.iterrows()
    }


def load_and_clean(path):
    df = pd.read_csv(path, thousands=',')
    df['Pixel_Count'] = df['Pixel_Count'].round().astype(int)
    return df


def run_mapping(fn_path, tp_path, tn_path, fp_path, output_path):
    for path in [fn_path, tp_path, tn_path, fp_path]:
        if not os.path.exists(path):
            print(f"File not found: {path}")
            return

    fn_df = load_and_clean(fn_path)
    tp_df = load_and_clean(tp_path)
    tn_df = load_and_clean(tn_path)
    fp_df = load_and_clean(fp_path)

    tp_lookup = build_lookup(tp_df)
    tn_lookup = build_lookup(tn_df)
    fp_lookup = build_lookup(fp_df)

    results   = []
    unmatched = []

    for _, row in fn_df.iterrows():
        fn_pattern = str(row['Pattern']).strip()
        fn_gen_key = row['Generalization_Case']
        fn_count   = row['Pixel_Count']

        conjugate = flip_pattern(fn_pattern, FLIP_INDEX)
        if conjugate is None:
            unmatched.append({'FN_Pattern': fn_pattern, 'FN_Gen_Key': fn_gen_key,
                              'FN_Pixel_Count': fn_count, 'Reason': 'flip_failed'})
            continue

        if conjugate not in tp_lookup:
            unmatched.append({'FN_Pattern': fn_pattern, 'FN_Gen_Key': fn_gen_key,
                              'FN_Pixel_Count': fn_count, 'Reason': 'no_match_in_TP'})
            continue

        tp_gen_key, tp_count = tp_lookup[conjugate]
        tn_gen_key, tn_count = tn_lookup.get(fn_pattern, (None, 0))
        fp_gen_key, fp_count = fp_lookup.get(conjugate, (None, 0))

        results.append({
            'FN_Pattern'       : fn_pattern,
            'FN_Gen_Key'       : fn_gen_key,
            'FN_Pixel_Count'   : fn_count,
            'TN_Gen_Key'       : tn_gen_key,
            'TN_Pixel_Count'   : tn_count,
            'Conjugate_Pattern': conjugate,
            'TP_Gen_Key'       : tp_gen_key,
            'TP_Pixel_Count'   : tp_count,
            'FP_Gen_Key'       : fp_gen_key,
            'FP_Pixel_Count'   : fp_count,
        })

    if results:
        out_df = pd.DataFrame(results)
        out_df.to_csv(output_path, index=False)
        print(f"✅ {len(out_df)} mappings saved to {output_path}")
        print(f"   FN pixels : {out_df['FN_Pixel_Count'].sum()}")
        print(f"   TN pixels : {out_df['TN_Pixel_Count'].sum()}")
        print(f"   TP pixels : {out_df['TP_Pixel_Count'].sum()}")
        print(f"   FP pixels : {out_df['FP_Pixel_Count'].sum()}")
    else:
        print("⚠ No mappings found.")

    if unmatched:
        unmatched_path = output_path.replace('.csv', '_unmatched.csv')
        pd.DataFrame(unmatched).to_csv(unmatched_path, index=False)
        print(f"⚠  {len(unmatched)} unmatched FN rows → {unmatched_path}")
        print(f"   Unmatched pixel total: {sum(r['FN_Pixel_Count'] for r in unmatched)}")


if __name__ == "__main__":
    fn_file  = sys.argv[1] if len(sys.argv) > 1 else FN_GENERALIZED
    tp_file  = sys.argv[2] if len(sys.argv) > 2 else TP_GENERALIZED
    tn_file  = sys.argv[3] if len(sys.argv) > 3 else TN_GENERALIZED
    fp_file  = sys.argv[4] if len(sys.argv) > 4 else FP_GENERALIZED
    out_file = sys.argv[5] if len(sys.argv) > 5 else OUTPUT_FILE
    run_mapping(fn_file, tp_file, tn_file, fp_file, out_file)