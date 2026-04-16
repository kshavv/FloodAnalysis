import pandas as pd
import os
import sys

INPUT_FILE  = 'output/FP_to_TN_mapping.csv'
OUTPUT_FILE = 'output/FP_to_TN_mapping_summary.csv'


def load_and_clean(path):
    df = pd.read_csv(path, thousands=',')
    for col in ['FP_Pixel_Count', 'TP_Pixel_Count', 'TN_Pixel_Count', 'FN_Pixel_Count']:
        df[col] = df[col].round().astype(int)
    return df


def summarize_mapping(input_path, output_path):
    if not os.path.exists(input_path):
        print(f"File not found: {input_path}")
        return

    df = load_and_clean(input_path)
    group_cols = ['FP_Gen_Key', 'TN_Gen_Key']

    agg_df = df.groupby(group_cols, dropna=False).agg(
        FP_Pixel_Count=('FP_Pixel_Count', 'sum'),
        TP_Pixel_Count=('TP_Pixel_Count', 'sum'),
        TN_Pixel_Count=('TN_Pixel_Count', 'sum'),
        FN_Pixel_Count=('FN_Pixel_Count', 'sum'),
        Pattern_Count =('FP_Pattern',     'count'),
    ).reset_index()

    agg_df['FP_TP_Ratio'] = agg_df.apply(
        lambda r: round(r['FP_Pixel_Count'] / r['TP_Pixel_Count'], 4)
                  if r['TP_Pixel_Count'] != 0 else r['FP_Pixel_Count'], axis=1
    )
    agg_df['TN_FN_Ratio'] = agg_df.apply(
        lambda r: round(r['TN_Pixel_Count'] / r['FN_Pixel_Count'], 4)
                  if r['FN_Pixel_Count'] != 0 else r['TN_Pixel_Count'], axis=1
    )

    agg_df = agg_df[[
        'FP_Gen_Key', 'FP_Pixel_Count',
        'TP_Pixel_Count', 'FP_TP_Ratio',
        'TN_Gen_Key', 'TN_Pixel_Count',
        'FN_Pixel_Count', 'TN_FN_Ratio',
        'Pattern_Count'
    ]]
    agg_df = agg_df.sort_values(by='FP_Pixel_Count', ascending=False)

    total_row = pd.DataFrame([{
        'FP_Gen_Key'    : 'TOTAL',
        'FP_Pixel_Count': agg_df['FP_Pixel_Count'].sum(),
        'TP_Pixel_Count': agg_df['TP_Pixel_Count'].sum(),
        'FP_TP_Ratio'   : '',
        'TN_Gen_Key'    : 'TOTAL',
        'TN_Pixel_Count': agg_df['TN_Pixel_Count'].sum(),
        'FN_Pixel_Count': agg_df['FN_Pixel_Count'].sum(),
        'TN_FN_Ratio'   : '',
        'Pattern_Count' : agg_df['Pattern_Count'].sum(),
    }])

    agg_df = pd.concat([agg_df, total_row], ignore_index=True)
    agg_df.to_csv(output_path, index=False)
    print(f"✅ Summary saved to {output_path}")
    print(f"   Unique FP->TN key pairs : {len(agg_df) - 1}")
    print(f"   Total FP pixels         : {agg_df.iloc[-1]['FP_Pixel_Count']}")
    print(f"   Total TP pixels         : {agg_df.iloc[-1]['TP_Pixel_Count']}")
    print(f"   Total TN pixels         : {agg_df.iloc[-1]['TN_Pixel_Count']}")
    print(f"   Total FN pixels         : {agg_df.iloc[-1]['FN_Pixel_Count']}")


if __name__ == "__main__":
    input_file  = sys.argv[1] if len(sys.argv) > 1 else INPUT_FILE
    output_file = sys.argv[2] if len(sys.argv) > 2 else OUTPUT_FILE
    summarize_mapping(input_file, output_file)