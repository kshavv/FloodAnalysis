import pandas as pd
import os
import sys
import glob

def convert_nw_to_n(input_path, output_path):
    """Replace NW with N in the pattern column of a CSV file."""
    if not os.path.exists(input_path):
        print(f"File not found: {input_path}")
        return

    df = pd.read_csv(input_path, thousands=',')

    if 'pattern' not in df.columns:
        print(f"⚠ No 'pattern' column found in {input_path}")
        return

    before = df['pattern'].str.contains('NW').sum()
    df['pattern'] = df['pattern'].str.replace('NW', 'N', regex=False)
    after = df['pattern'].str.contains('NW').sum()

    df.to_csv(output_path, index=False)
    print(f"✅ {input_path} → {output_path}")
    print(f"   Rows with NW before: {before}, after: {after}")


if __name__ == "__main__":
    # Convert all 4 input files by default
    input_dir  = sys.argv[1] if len(sys.argv) > 1 else 'input'
    output_dir = sys.argv[2] if len(sys.argv) > 2 else 'input'  # overwrite in place by default

    os.makedirs(output_dir, exist_ok=True)

    for name in ['TP', 'FP', 'FN', 'TN']:
        input_path  = os.path.join(input_dir,  f'{name}.csv')
        output_path = os.path.join(output_dir, f'{name}.csv')
        convert_nw_to_n(input_path, output_path)