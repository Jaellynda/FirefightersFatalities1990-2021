"""Clean the USFA firefighter-fatality export into an analysis-ready, de-identified CSV.

Source: U.S. Fire Administration, https://apps.usfa.fema.gov/firefighter-fatalities/
        (download link "Download our data CSV" -> /api/csv)

    python scripts/prepare_data.py path/to/usfa_export.csv

Names, department addresses, memorial-fund details and free-text summaries are
dropped: they aren't needed for aggregate analysis and the summaries often name people.
"""

import io
import re
import sys

import pandas as pd

KEEP = {
    "Age": "age", "Rank": "rank", "Classification": "classification",
    "Incident Date": "incident_date", "Date of Death": "date_of_death",
    "Cause of Fatal Injury": "cause", "Nature of Fatal Injury": "nature",
    "Activity": "activity", "Emergency": "emergency", "Duty": "duty",
    "Property Type": "property_type", "Dept State": "state",
}


def load_usfa(path: str) -> pd.DataFrame:
    raw = open(path, encoding="latin-1").read()
    # A few address fields are wrapped in doubled quotes (""123 Main St""), which breaks CSV parsing.
    raw = re.sub(r',""([^",\n][^"\n]*?)"",', r',"\1",', raw)
    # First line is a provisional-data disclaimer, not the header.
    return pd.read_csv(io.StringIO(raw), skiprows=1, dtype=str)


def clean(df: pd.DataFrame, first_year: int = 1990, last_year: int = 2021) -> pd.DataFrame:
    df = df[list(KEEP)].rename(columns=KEEP)
    df = df.apply(lambda s: s.str.strip()).replace({"": pd.NA, "Unknown": pd.NA})
    df["age"] = pd.to_numeric(df["age"], errors="coerce")
    for col in ["incident_date", "date_of_death"]:
        df[col] = pd.to_datetime(df[col], errors="coerce", format="%m/%d/%Y")
    df["year"] = df["date_of_death"].dt.year
    df = df[df["year"].between(first_year, last_year)].copy()
    df["year"] = df["year"].astype(int)
    df["classification_group"] = df["classification"].replace({
        "Wildland Full-Time": "Wildland", "Wildland Contract": "Wildland", "Wildland Part-Time": "Wildland",
        "Paid-on-Call": "Part-Time/Paid-on-Call", "Part-Time (Paid)": "Part-Time/Paid-on-Call",
    })
    return df.sort_values("date_of_death").reset_index(drop=True)


if __name__ == "__main__":
    out = clean(load_usfa(sys.argv[1]))
    out.to_csv("data/ff_fatalities_1990_2021.csv", index=False, date_format="%Y-%m-%d")
    print(f"Saved {len(out)} records, {out['year'].min()}-{out['year'].max()}")
