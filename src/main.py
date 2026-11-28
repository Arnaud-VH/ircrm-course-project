#Runs the whole project in order: python src/main.py
from get_data import download_all_series, build_panel, save_panel, load_panel
from plot_dates import plot_selected_dates
from fit_static import fit_one_date

#Set to False to reuse the CSVs already in data/raw/ instead of downloading again
DOWNLOAD = False

#Step 1: data
if DOWNLOAD:
    download_all_series()
save_panel(build_panel())
panel = load_panel()
plot_selected_dates(panel)

#Step 2: static fits (one date for now, to check the method)
fit_one_date(panel, "2018-12-31")
