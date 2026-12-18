# Installs the libraries Q1.py-Q5.py need into JMP's built-in Python.
import jmputils
jmputils.jpip('install', 'numpy pandas>=2.2,<3 scipy>=1.12 statsmodels>=0.14.4 matplotlib>=3.8 openpyxl>=3.1.2 XlsxWriter>=3.2')
import numpy, pandas, scipy, statsmodels, matplotlib, openpyxl, xlsxwriter
print('INSTALLED', numpy.__version__, pandas.__version__, scipy.__version__, statsmodels.__version__, matplotlib.__version__)
