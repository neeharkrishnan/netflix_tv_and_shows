"""Before-and-after measurements for the preprocessing walkthrough."""

import pandas as pd

from data_cleaning_and_preprocessing import catalog_path, clean_catalog


def comparison(raw, cleaned):
    shared = raw.columns.intersection(cleaned.columns)

    def measures(frame):
        return [
            len(frame), len(frame.columns), frame.duplicated().sum(),
            frame[shared].isna().sum().sum(), frame.isna().sum().sum(),
        ]

    return pd.DataFrame({
        "Measure": ["Rows", "Columns", "Exact duplicate rows",
                    "Missing cells · shared columns", "Missing cells · all columns"],
        "Original": measures(raw),
        "Cleaned": measures(cleaned),
    })


def missing_by_field(raw, cleaned):
    shared = raw.columns.intersection(cleaned.columns)
    counts = pd.DataFrame({
        "Original": raw[shared].isna().sum(),
        "Cleaned": cleaned[shared].isna().sum(),
    })
    return counts.loc[counts.max(axis=1).gt(0)].sort_values("Original")


if __name__ == "__main__":
    raw = pd.read_csv(catalog_path())
    cleaned, _ = clean_catalog(raw)
    print(comparison(raw, cleaned).to_string(index=False))
    print(missing_by_field(raw, cleaned))
