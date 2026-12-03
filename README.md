# ircrm-course-project
Course project for the Interest Rate and Credit Risk Models at ISEG, University of Lisbon

The project fits the Nelson-Siegel and Svensson models to US Treasury yield curves on ten dates between 2018 and 2026, and tests whether the extra hump in Svensson is justified (likelihood-ratio test and F-test). The fits are repeated without the 20Y yield.

## How to run
The project was run with Python 3.13. From the project folder:

```
pip install numpy pandas scipy matplotlib
python src/main.py
```

This takes about a minute. The script downloads the yields from FRED into `data/raw/` and keeps the sample from 2 January 2018 to 25 November 2026, the period used in the report. FRED may revise past data, so the results could differ slightly from the report. To rerun without downloading again, set `DOWNLOAD = False` in `src/main.py`.

## Structure
- `src/main.py`: runs every step in order
- `src/settings.py`: file paths, FRED series and selected dates
- `src/get_data.py`: downloads the yields and builds the clean panel
- `src/plot_dates.py`: plots of the observed curves and the 20Y yield
- `src/curves.py`: Nelson-Siegel and Svensson formulas
- `src/fit_static.py`: fits both models and plots the results
- `src/lr_test.py`: likelihood-ratio test and F-test
- `src/tables.py`: saves the tables as CSV and LaTeX
- `data/`: raw FRED files and the clean panel (created when the script runs)
- `output/`: figures and tables (created when the script runs)
