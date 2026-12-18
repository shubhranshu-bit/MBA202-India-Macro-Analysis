# Runs Q1.py-Q5.py unchanged inside JMP's Python.
# JMP does not define __file__; runpy.run_path sets it exactly as "python Q1.py" would.
import runpy, sys, os, traceback
HERE = r'C:\Users\subhr\Downloads'
os.chdir(HERE)
for q in range(1, 6):
    path = os.path.join(HERE, f'Q{q}.py')
    sys.argv = [path]
    try:
        runpy.run_path(path, run_name='__main__')
        print(f'Q{q}: OK')
    except Exception:
        print(f'Q{q}: FAILED')
        traceback.print_exc()
print('DONE - outputs are in', os.path.join(HERE, 'Results'))
