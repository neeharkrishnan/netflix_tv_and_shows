"""Read the Netflix catalog and prepare a separate frame for analysis."""

from pathlib import Path

import pandas as pd


def catalog_path():
    project = Path(__file__).resolve().parent
    for directory in (project, project.parent):
        path = directory / "netflix_titles.csv"
        if path.is_file():
            return path
    raise FileNotFoundError("Place netflix_titles.csv in the project folder or its parent folder.")


def clean_catalog(raw):
    df = raw.drop_duplicates().drop(columns="description").copy()
    for column in df.select_dtypes(include=["object", "string"]):
        df[column] = df[column].str.strip()

    misplaced = (
        df["type"].eq("Movie")
        & df["duration"].isna()
        & df["rating"].str.fullmatch(r"\d+ min", na=False)
    )
    df.loc[misplaced, "duration"] = df.loc[misplaced, "rating"]
    df.loc[misplaced, "rating"] = pd.NA
    categories = ["director", "cast", "country", "rating"]
    df[categories] = df[categories].fillna("Unknown")

    df["date_added"] = pd.to_datetime(df["date_added"], format="%B %d, %Y", errors="coerce")
    df["added_year"] = df["date_added"].dt.year.astype("Int64")
    for column, kind, pattern in (
        ("movie_duration", "Movie", r"^(\d+) min$"),
        ("seasons", "TV Show", r"^(\d+) Seasons?$"),
    ):
        values = df["duration"].where(df["type"].eq(kind)).str.extract(pattern, expand=False)
        df[column] = values.astype("Int64")
    return df.reset_index(drop=True), int(misplaced.sum())


if __name__ == "__main__":
    cleaned, repairs = clean_catalog(pd.read_csv(catalog_path()))
    print(f"{len(cleaned):,} titles · {repairs} misplaced runtimes corrected")
    print(cleaned.head().to_string(index=False))
