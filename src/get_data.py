#Download US Treasury constant-maturity yields from FRED and build a tidy panel.
#Raw files are saved untouched in data/raw/, the clean panel goes to data/clean/.
import urllib.request

import pandas as pd

from settings import RAW_DIR, CLEAN_DIR, SERIES, START_DATE, END_DATE

FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}"


def download_all_series():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for series_id in SERIES:
        urllib.request.urlretrieve(FRED_URL.format(series_id), RAW_DIR / f"{series_id}.csv")
        print(f"downloaded {series_id}")


def read_series(series_id):
    #FRED leaves the value empty (or writes ".") on market holidays
    df = pd.read_csv(RAW_DIR / f"{series_id}.csv", na_values=".")
    df = df.rename(columns={"observation_date": "date"})
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date")[series_id]


def build_panel():
    columns = []
    for series_id, maturity in SERIES.items():
        columns.append(read_series(series_id).rename(maturity))
    panel = pd.concat(columns, axis=1)
    panel = panel[(panel.index >= START_DATE) & (panel.index <= END_DATE)]

    #Keep only days where every maturity is quoted, so each curve has n = 11 points
    n_before = len(panel)
    panel = panel.dropna()
    print(f"dropped {n_before - len(panel)} of {n_before} days with missing yields")
    return panel


def save_panel(panel):
    #Columns are maturities in years, values are yields in percent
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    panel.to_csv(CLEAN_DIR / "yields.csv", float_format="%.4f")
    print(f"saved panel: {len(panel)} days, {panel.index[0].date()} to {panel.index[-1].date()}")


def load_panel():
    panel = pd.read_csv(CLEAN_DIR / "yields.csv", index_col=0, parse_dates=True)
    #Take the maturities from SERIES, the CSV header rounds 1/12 to 0.0833
    panel.columns = list(SERIES.values())
    return panel
