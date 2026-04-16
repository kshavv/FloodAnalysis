@echo off
echo ========================================
echo  Running Generalization + Aggregation
echo ========================================

if not exist "output" mkdir output

for %%T in (TP FP FN TN) do (
    echo.
    echo [%%T] Step 1: Generalizing input/%%T.csv ...
    python generalize.py "input/%%T.csv" "output/%%T_generalized.csv" 4 "generalization_rules.csv"
    if errorlevel 1 (
        echo [%%T] ERROR - generalization failed. Skipping aggregation.
    ) else (
        echo [%%T] Step 2: Aggregating output/%%T_generalized.csv ...
        python aggregate.py "output/%%T_generalized.csv" "output/%%T_summary.csv"
        if errorlevel 1 (
            echo [%%T] ERROR - aggregation failed.
        ) else (
            echo [%%T] Done.
        )
    )
)

echo.
echo Step 3: Mapping FP to TN ...
python mapping.py "output/FP_generalized.csv" "output/TN_generalized.csv" "output/TP_generalized.csv" "output/FN_generalized.csv" "output/FP_to_TN_mapping.csv"

echo Step 4: Mapping FN to TP ...
python fn_mapping.py "output/FN_generalized.csv" "output/TP_generalized.csv" "output/TN_generalized.csv" "output/FP_generalized.csv" "output/FN_to_TP_mapping.csv"

echo Step 5: Summarizing FP to TN mapping ...
python summarize_mapping.py "output/FP_to_TN_mapping.csv" "output/FP_to_TN_mapping_summary.csv"

echo Step 6: Summarizing FN to TP mapping ...
python summarize_fn_mapping.py "output/FN_to_TP_mapping.csv" "output/FN_to_TP_mapping_summary.csv"

echo.
echo ========================================
echo  All done!
echo ========================================
pause