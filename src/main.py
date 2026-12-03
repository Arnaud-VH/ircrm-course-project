#Runs the whole project in order: python src/main.py
import pandas as pd

from get_data import download_all_series, build_panel, save_panel, load_panel
from plot_dates import plot_selected_dates, plot_20y_kink
from fit_static import fit_all_dates, check_fits, plot_all_fits
from lr_test import test_results, compare_without_20y, print_critical_values
from tables import save_parameter_table, save_test_table, save_comparison_table

#Downloads the yields from FRED into data/raw/.
#Set to False to reuse the CSVs already there instead of downloading again.
DOWNLOAD = True

#Step 1: data
if DOWNLOAD:
    download_all_series()
save_panel(build_panel())
panel = load_panel()
plot_selected_dates(panel)
plot_20y_kink(panel)

#Step 2: static fits on every date, with all 11 maturities and without the 20Y,
#since the 20Y yield sticks out above its neighbours on the later dates
panel_no20 = panel.drop(columns=20.0)
results_all = fit_all_dates(panel, make_plots=True)
results_no20 = fit_all_dates(panel_no20, make_plots=False)
check_fits(panel, results_all)
plot_all_fits(panel, results_all)
save_parameter_table(results_all, "parameters_all")

#Step 3: likelihood-ratio test and small-sample F-test on all 11 maturities
test_table = test_results(results_all)
save_test_table(test_table)
print_critical_values(n=len(panel.columns))
pd.set_option("display.width", 250)
print(test_table.round(3).to_string())

#Step 4: what changes in the fit and lambda when the 20Y point is left out
comparison = compare_without_20y(results_all, results_no20)
save_comparison_table(comparison)
print(comparison.round(4).to_string())
