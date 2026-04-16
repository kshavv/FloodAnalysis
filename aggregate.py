import pandas as pd
import os
import sys


def generate_summary(input_path, output_path):
    try:
        df = pd.read_csv(input_path, thousands=',')

        if df.empty:
            print("The input file is empty.")
            return

        df['Pixel_Count'] = df['Pixel_Count'].round().astype(int)

        summary_df = df.groupby('Generalization_Case')['Pixel_Count'].sum().reset_index()
        summary_df.columns = ['Generalization_Key', 'Total_Pixel_Count']
        summary_df = summary_df.sort_values(by='Total_Pixel_Count', ascending=False)

        total_row = pd.DataFrame([{
            'Generalization_Key': 'TOTAL',
            'Total_Pixel_Count' : summary_df['Total_Pixel_Count'].sum()
        }])
        summary_df = pd.concat([summary_df, total_row], ignore_index=True)

        summary_df.to_csv(output_path, index=False)
        print(f"✅ Summary saved to: {os.path.abspath(output_path)}")

    except Exception as e:
        print(f"An error occurred: {e}")


if __name__ == "__main__":
    input_file  = sys.argv[1] if len(sys.argv) > 1 else 'TP_generalized.csv'
    output_file = sys.argv[2] if len(sys.argv) > 2 else 'TP_summary.csv'
    generate_summary(input_file, output_file)