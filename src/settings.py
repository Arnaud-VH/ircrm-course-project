#Shared settings for all scripts: where files live and which data we use
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
CLEAN_DIR = ROOT / "data" / "clean"
FIGURE_DIR = ROOT / "output" / "figures"
TABLE_DIR = ROOT / "output" / "tables"

#FRED constant-maturity Treasury series and their maturity in years
SERIES = {
    "DGS1MO": 1 / 12,
    "DGS3MO": 3 / 12,
    "DGS6MO": 6 / 12,
    "DGS1": 1,
    "DGS2": 2,
    "DGS3": 3,
    "DGS5": 5,
    "DGS7": 7,
    "DGS10": 10,
    "DGS20": 20,
    "DGS30": 30,
}

MATURITY_LABELS = ["1M", "3M", "6M", "1Y", "2Y", "3Y", "5Y", "7Y", "10Y", "20Y", "30Y"]

#Sample kept in the clean panel. The end date keeps a new download
#to the same period as the report.
START_DATE = "2018-01-01"
END_DATE = "2026-11-25"

#Dates for the static fits, chosen to cover different curve shapes.
#April-May 2023 is avoided: the debt-ceiling standoff distorted 1M bill yields.
SELECTED_DATES = {
    "2018-01-31": "normal, upward sloping",
    "2018-12-31": "hump at 1Y, dip at 3Y",
    "2019-02-28": "flat",
    "2019-08-30": "inverted short end, U-shaped",
    "2021-03-31": "steep, short rates at zero",
    "2022-09-30": "humped at 3Y",
    "2023-07-31": "deeply inverted",
    "2023-10-31": "inverted short end, hump at 20Y",
    "2024-08-30": "inverted to 5Y, then rising",
    "2026-11-25": "latest, gently upward",
}

#First auction of the new 20Y bond. Before this date the Treasury curve used
#composites of older bonds around 20Y instead of a newly issued one.
NEW_20Y_AUCTION = "2020-05-20"
