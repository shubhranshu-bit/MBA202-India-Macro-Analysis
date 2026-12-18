# Running Q1–Q5 inside JMP

Q1.py–Q5.py were run unchanged in **JMP Student Edition 19** (built-in Python 3.13) on 18 Dec 2026.

1. `jmp_install_packages.py` installs the required libraries into JMP's Python
   (numpy 2.5.5, pandas 2.3.3, scipy 1.18.1, statsmodels 0.15.0, matplotlib 3.11.2).
   Open it in JMP (File > Open) and choose Edit > Run Script.
2. `run_Q1_to_Q5_in_jmp.py` runs Q1.py–Q5.py one after another. JMP does not define
   `__file__`, so the launcher uses `runpy.run_path`, which sets it exactly as
   `python Q1.py` would. Edit `HERE` if your scripts live in another folder.

`Results_JMP/` holds the outputs produced inside JMP. Compared cell by cell with the
Python outputs in `../Results/`: 95 sheets, 34,821 cells, **0 mismatches**
(largest relative difference 1e-12, floating-point noise).
