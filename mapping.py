import pandas as pd
import os
import sys

FP_GENERALIZED = 'output/FP_generalized.csv'
TN_GENERALIZED = 'output/TN_generalized.csv'
TP_GENERALIZED = 'output/TP_generalized.csv'
FN_GENERALIZED = 'output/FN_generalized.csv'
OUTPUT_FILE    = 'output/FP_to_TN_mapping.csv'
FLIP_INDEX     = 4


def flip_pattern(pattern: str, index: int) -> str:
    """Flip W -> N at the given index. In FP, index 4 is always W."""
    parts = pattern.split('-')
    if index >= len(parts):
        return None
    if parts[index] != 'W':
        print(f"⚠ Unexpected value at index {index}: '{parts[index]}' in pattern: {pattern}")
        return None
    parts[index] = 'N'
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


def run_mapping(fp_path, tn_path, tp_path, fn_path, output_path):
    for path in [fp_path, tn_path, tp_path, fn_path]:
        if not os.path.exists(path):
            print(f"File not found: {path}")
            return

    fp_df = load_and_clean(fp_path)
    tn_df = load_and_clean(tn_path)
    tp_df = load_and_clean(tp_path)
    fn_df = load_and_clean(fn_path)

    tn_lookup = build_lookup(tn_df)
    tp_lookup = build_lookup(tp_df)
    fn_lookup = build_lookup(fn_df)

    results   = []
    unmatched = []

    for _, row in fp_df.iterrows():
        fp_pattern = str(row['Pattern']).strip()
        fp_gen_key = row['Generalization_Case']
        fp_count   = row['Pixel_Count']

        conjugate = flip_pattern(fp_pattern, FLIP_INDEX)
        if conjugate is None:
            unmatched.append({'FP_Pattern': fp_pattern, 'FP_Gen_Key': fp_gen_key,
                              'FP_Pixel_Count': fp_count, 'Reason': 'flip_failed'})
            continue

        if conjugate not in tn_lookup:
            unmatched.append({'FP_Pattern': fp_pattern, 'FP_Gen_Key': fp_gen_key,
                              'FP_Pixel_Count': fp_count, 'Reason': 'no_match_in_TN'})
            continue

        tn_gen_key, tn_count = tn_lookup[conjugate]
        tp_gen_key, tp_count = tp_lookup.get(fp_pattern, (None, 0))
        fn_gen_key, fn_count = fn_lookup.get(conjugate, (None, 0))

        results.append({
            'FP_Pattern'       : fp_pattern,
            'FP_Gen_Key'       : fp_gen_key,
            'FP_Pixel_Count'   : fp_count,
            'TP_Gen_Key'       : tp_gen_key,
            'TP_Pixel_Count'   : tp_count,
            'Conjugate_Pattern': conjugate,
            'TN_Gen_Key'       : tn_gen_key,
            'TN_Pixel_Count'   : tn_count,
            'FN_Gen_Key'       : fn_gen_key,
            'FN_Pixel_Count'   : fn_count,
        })

    if results:
        out_df = pd.DataFrame(results)
        out_df.to_csv(output_path, index=False)
        print(f"✅ {len(out_df)} mappings saved to {output_path}")
        print(f"   FP pixels : {out_df['FP_Pixel_Count'].sum()}")
        print(f"   TP pixels : {out_df['TP_Pixel_Count'].sum()}")
        print(f"   TN pixels : {out_df['TN_Pixel_Count'].sum()}")
        print(f"   FN pixels : {out_df['FN_Pixel_Count'].sum()}")
    else:
        print("⚠ No mappings found.")

    if unmatched:
        unmatched_path = output_path.replace('.csv', '_unmatched.csv')
        pd.DataFrame(unmatched).to_csv(unmatched_path, index=False)
        print(f"⚠  {len(unmatched)} unmatched FP rows → {unmatched_path}")
        print(f"   Unmatched pixel total: {sum(r['FP_Pixel_Count'] for r in unmatched)}")


if __name__ == "__main__":
    fp_file  = sys.argv[1] if len(sys.argv) > 1 else FP_GENERALIZED
    tn_file  = sys.argv[2] if len(sys.argv) > 2 else TN_GENERALIZED
    tp_file  = sys.argv[3] if len(sys.argv) > 3 else TP_GENERALIZED
    fn_file  = sys.argv[4] if len(sys.argv) > 4 else FN_GENERALIZED
    out_file = sys.argv[5] if len(sys.argv) > 5 else OUTPUT_FILE
    run_mapping(fp_file, tn_file, tp_file, fn_file, out_file)