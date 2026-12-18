# MBA202 | India Macroeconomic Analysis (Q1–Q5)

All five questions in **one Python file**: [`mba202_india_macro.py`](mba202_india_macro.py).

| Q | Topic | Function |
|---|-------|----------|
| 1 | Growth, linear and HP trends, turning points, endpoint revisions | `q1()` |
| 2 | Consumption and investment models, elasticities, scenarios | `q2()` |
| 3 | Industrial gaps, Phillips curves, monetary rules, rate scenarios | `q3()` |
| 4 | Central government finances, debt dynamics, projections | `q4()` |
| 5 | Bank rates, credit, lag selection, holdout test, durables outlook | `q5()` |

## Run

Python 3.11 or 3.12.

```bash
pip install -r requirements.txt
python mba202_india_macro.py          # all questions
python mba202_india_macro.py 2 4      # only Q2 and Q4
python mba202_india_macro.py --book path/to/recalculated.xlsx
```

Each question writes `Results/Qn_Analysis.xlsx` (tables, regressions, Notes tab) and
`Results/Qn_Figures.pdf`. If you edit the input workbook, recalculate and save it in
Excel first: the code reads cached formula values. Keep sheet names and columns.

`pandas` is pinned below 3.0. pandas 3 changes how missing values convert to text and
breaks the Excel column-width step.

## Contents

```
mba202_india_macro.py          consolidated Q1–Q5 code
requirements.txt
data/MBA202_India_Macro_IB.xlsx   original input workbook
Results/                       outputs from running the code
MBA202_Figures_300dpi.zip      every figure page as a 300 DPI JPG (21 images)
verification_log.txt           cell-by-cell check against the original outputs
jmp/                           launcher scripts and outputs from running Q1–Q5 inside JMP 19
tools/                         rebuild and verification helpers
```

## Verification

The outputs in `Results/` were compared cell by cell with the original Q1–Q5 outputs:
95 sheets, 34,821 cells, **0 mismatches** (largest relative difference 1e-12, floating-point noise).

## Notes

- **Input data.** `data/MBA202_India_Macro_IB.xlsx` is the original course workbook
  (Guide, Q1–Q5, Raw GDP 2011, Raw GDP 2022, Raw monthly, Factors, Sources).
  `tools/rebuild_input_workbook.py` can rebuild its Q1–Q5 input columns from the Data tabs
  of a set of outputs, if the workbook is ever missing.
- Regression errors are conventional OLS. Treat estimates as descriptive associations.
- Scenario assumptions are illustrative. Q5 holds out the final 12 observed IIP growth targets.

## JMP

Q1–Q5 were also run inside JMP Student Edition 19's built-in Python. Their outputs
(`jmp/Results_JMP/`) are identical to the Python outputs: 34,821 cells, 0 mismatches.
See [`jmp/README.md`](jmp/README.md).
