import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data_cleaning_and_preprocessing import catalog_path, clean_catalog
from data_inspection import comparison, missing_by_field
from exploratory_and_analysis import (
    PALETTE, TERRACOTTA, FOREST, SAGE, CREAM, annual_chart, annual_counts, column_chart,
    credit_counts, horizontal_chart, style_figure,
)


st.set_page_config(page_title="The Netflix catalog", layout="wide")
st.html("""
<style>
/* Native theme settings also reach portal menus and canvas-based tables. */
:root {--cream: #F0E8DA; --sand: #E4D9C8; --forest: #273C35; --secondary: #536357;
       --rule: #BCAF98; --terra: #924634; --gold: #B99A64;}
html, body, #root, .stApp, .stMain, [data-testid="stAppViewContainer"] {background-color: var(--cream);}
.stAppHeader, .mast, .stApp [role="tablist"] {background: var(--forest); color: var(--cream);}
.stAppHeader button {color: var(--cream);}
.stAppHeader button:hover {background: var(--sand); color: var(--forest);}
.stMainBlockContainer {max-width: 1220px; padding: 2.9rem clamp(1rem, 4vw, 4rem) 4rem;}
.stApp h1, .stApp h2, .stApp h3 {font-family: Manrope, sans-serif; letter-spacing: -.025em;}
.stApp h2 {font-size: 1.48rem; font-weight: 600; padding: .65rem 0 .15rem;}
.stApp h3 {font-size: 1.08rem; font-weight: 600; line-height: 1.4; padding: .35rem 0 0;}
.mast {padding: 1.25rem 1rem; display: flex; align-items: baseline; justify-content: space-between;
       gap: 1rem; border: 1px solid var(--rule); border-radius: 5px;}
.stApp .mast h1 {color: var(--cream); font-weight: 700; font-size: clamp(2rem, 4vw, 3.1rem);
                 line-height: 1.1; margin: 0; padding: 0;}
.mast span {font-size: .9rem; color: var(--cream);}
.stApp [role="tablist"] {gap: 0; height: auto; flex-wrap: wrap; border-radius: 5px;}
.stApp [role="tab"] {height: auto; padding: .65rem clamp(.65rem, 2vw, 1.4rem);
                     color: #92AA9B; font-weight: 600;}
.stApp [role="tab"]:hover, .stApp [role="tab"][aria-selected="true"] {color: var(--cream);}
.stApp [role="tab"][aria-selected="true"] {border-bottom: 2px solid var(--gold);}
.stApp [data-baseweb="tab-highlight"] {background: var(--gold);}
.stApp [role="tab"]:focus-visible {outline: 2px solid var(--gold); outline-offset: -3px;}
.stApp [data-testid="stCaptionContainer"] p {color: var(--secondary); line-height: 1.5;}
.ledger, [data-testid="stPlotlyChart"], [data-testid="stDataFrame"] {
  background: var(--sand); border-radius: 5px; box-shadow: none;
}
.ledger, [data-testid="stPlotlyChart"] {border: 1px solid var(--rule);}
[data-testid="stPlotlyChart"] {overflow: hidden;}
.ledger {display: grid; grid-template-columns: repeat(var(--cols), 1fr); margin: .35rem 0 .7rem;}
.ledger div {padding: .9rem 1rem;}
.ledger dt {font-size: .83rem; color: var(--secondary);}
.ledger dd {margin: .15rem 0 0; font: 700 clamp(1.45rem, 3vw, 2.05rem)/1.2 Manrope, sans-serif;
            color: var(--forest); letter-spacing: -.025em; font-variant-numeric: tabular-nums;}
[data-baseweb="popover"] [role="listbox"], [data-testid="stSidebar"], [data-testid="stAlertContainer"] {
  background: var(--sand); color: var(--forest);
}
[data-testid="stAlertContainer"] {border: 1px solid var(--rule); border-inline-start: 3px solid var(--terra);}
@media (max-width: 700px) {
  .mast {display: block;} .mast span {display: block; margin-top: .5rem;}
  .ledger {grid-template-columns: repeat(2, 1fr);}
  .stMainBlockContainer {padding-top: 3.4rem;}
}
</style>
""")
st.html('<header class="mast"><h1>The Netflix catalog</h1>'
        '<span>Data preprocessing &amp; visualization</span></header>')


@st.cache_data
def load_catalog(path, modified):
    # File modification time is part of the cache key.
    raw = pd.read_csv(path)
    cleaned, repairs = clean_catalog(raw)
    return raw, cleaned, repairs


def metrics(items):
    cells = "".join(f"<div><dt>{label}</dt><dd>{value:,}</dd></div>" for label, value in items)
    st.html(f'<dl class="ledger" style="--cols:{len(items)}">{cells}</dl>')


def plot(fig, height=300):
    st.plotly_chart(style_figure(fig, height), width="stretch", theme=None,
                    config={"displayModeBar": False, "scrollZoom": False})


def preprocessing(raw, df, repairs):
    st.header("Original dataset", anchor=False)
    st.write("Each row in netflix_titles.csv describes a movie or TV show in this catalog snapshot. "
             "It records production credits, genres, audience rating, duration, release year and the date Netflix added the title.")
    metrics([("Source rows", len(raw)), ("Source columns", len(raw.columns)),
             ("Missing cells", raw.isna().sum().sum()), ("Exact duplicate rows", raw.duplicated().sum())])

    left, right = st.columns(2, gap="large")
    with left:
        st.header("What needed attention?", anchor=False)
        missing = missing_by_field(raw, df)
        st.write(f"Director credits are missing from {raw.director.isna().sum():,} rows. "
                 f"In {repairs} movie records, the rating field contains minutes and the duration field is empty.")
        st.subheader("Missing cells by source field", anchor=False)
        fig = go.Figure()
        for name, color in [("Original", SAGE), ("Cleaned", TERRACOTTA)]:
            fig.add_bar(name=name, x=missing[name], y=missing.index, orientation="h",
                        marker_color=color, text=missing[name], texttemplate="%{text:,}",
                        textposition="outside", cliponaxis=False,
                        hovertemplate="%{y} · %{x:,} missing<extra>%{fullData.name}</extra>")
        fig.update_layout(barmode="group", legend=dict(y=1.04, yanchor="bottom"))
        fig.update_xaxes(range=[0, missing.max().max() * 1.24], title="Missing cells")
        fig.update_yaxes(showgrid=False)
        plot(fig, 320)
        st.caption("Fields shown have missing cells in either version. “Unknown” is a recorded placeholder and is counted as filled.")
    with right:
        st.header("Preprocessing operations", anchor=False)
        st.markdown(f"""
1. **Check exact duplicates.** Compare complete source rows and remove repeat copies. Rows removed: {raw.duplicated().sum():,}.
2. **Trim surrounding spaces.** Standardize text fields so labels and dates can be read consistently.
3. **Repair misplaced runtimes.** Move the {repairs} minute values into duration and mark the corresponding ratings as missing.
4. **Label missing categories.** Use “Unknown” for absent director, cast, country and rating values to preserve each title.
5. **Prepare dates and durations.** Parse dates and extract the year added. Convert movie minutes and TV seasons into separate numeric columns. Leave unavailable dates blank.
6. **Omit descriptions from the analysis.** The charts use structured catalog fields. The original CSV retains each synopsis.
""")
    st.divider()
    st.header("Cleaned dataset", anchor=False)
    st.dataframe(comparison(raw, df), hide_index=True, width="stretch")
    st.caption(f"Of the {df.isna().sum().sum():,} blank cells in the cleaned table, "
               f"{len(df):,} belong to the format-specific columns. Movies have no season count and TV shows have no runtime in minutes. "
               "A missing date also leaves its derived year blank.")
    # Show the same source records on both sides, including a visible repair.
    repaired = raw.index[raw.rating.str.fullmatch(r"\d+ min", na=False) & raw.duration.isna()]
    ids = pd.concat([raw.loc[repaired, "show_id"], raw.show_id]).drop_duplicates().head(5)
    for pane, label, frame in zip(st.columns(2, gap="large"), ["Original preview", "Cleaned preview"], [raw, df]):
        with pane:
            st.subheader(label, anchor=False)
            sample = frame.drop_duplicates("show_id").set_index("show_id").reindex(ids).reset_index()
            first = ["title", "rating", "duration", "director"]
            st.dataframe(sample, column_order=first + [c for c in sample if c not in first],
                         hide_index=True, width="stretch")
    st.caption("Both previews show the same five titles, beginning with the runtime corrections. Scroll across to inspect all fields.")


def visualizations(df):
    types = df.type.value_counts()
    countries = credit_counts(df.country)
    genres = credit_counts(df.listed_in)
    metrics([("Catalog titles", len(df)), ("Movies", types["Movie"]), ("TV shows", types["TV Show"]),
             ("Production countries", len(countries))])

    left, right = st.columns([1, 1.5], gap="large")
    with left:
        st.subheader("Movies and TV shows", anchor=False)
        fig = go.Figure(go.Pie(labels=["Movies", "TV shows"], values=types.reindex(["Movie", "TV Show"]),
                               hole=.66, sort=False, marker_colors=[TERRACOTTA, FOREST], insidetextfont_color=CREAM, textinfo="percent",
                               textposition="inside", insidetextorientation="horizontal",
                               hovertemplate="%{label} · %{value:,} titles<extra></extra>"))
        plot(fig)
        st.caption(f"Movies account for {types['Movie'] / len(df):.1%} of catalog titles.")
    with right:
        years = annual_counts(df.release_year)
        st.subheader("Titles by original release year", anchor=False)
        plot(annual_chart(years, TERRACOTTA, "Release year"))
        st.caption(f"{years.idxmax()} is the most represented release year, with {years.max():,} titles in this snapshot.")
    st.divider()
    for pane, title, counts, color, noun in zip(
        st.columns(2, gap="large"), ["Top production countries", "Top genres"],
        [countries, genres], [TERRACOTTA, FOREST], ["country", "genre"],
    ):
        with pane:
            st.subheader(title, anchor=False)
            plot(horizontal_chart(counts, color), 355)
            st.caption(f"The most frequent {noun} is {counts.index[0]} ({counts.iloc[0]:,} titles). "
                       f"Each title counts once per listed {noun}.")
    st.divider()
    st.subheader("Titles added to Netflix by year", anchor=False)
    additions = annual_counts(df.added_year)
    plot(annual_chart(additions, FOREST, "Year added to Netflix"), 260)
    last_date = df.date_added.max()
    st.caption(f"Recorded additions peaked in {additions.idxmax()} at {additions.max():,} titles. "
               f"The last recorded addition is in {last_date:%B %Y}. {df.added_year.isna().sum()} titles have no recorded addition date.")
    st.divider()
    st.subheader("Audience rating distribution", anchor=False)
    ratings = df.rating.value_counts()
    fig = column_chart(ratings, TERRACOTTA, "Audience rating")
    fig.update_traces(marker_color=[PALETTE[i % len(PALETTE)] for i in range(len(ratings))])
    fig.update_xaxes(tickangle=-45)
    plot(fig, 290)
    st.caption(f"{ratings.index[0]} is the most common rating ({ratings.iloc[0]:,} titles). "
               f"{df.rating.eq('Unknown').sum()} titles have no recorded rating.")
    st.divider()
    left, right = st.columns(2, gap="large")
    with left:
        st.subheader("Movie runtimes", anchor=False)
        minutes = df.movie_duration.dropna()
        fig = go.Figure(go.Histogram(x=minutes, xbins=dict(start=0, size=10), marker_color=TERRACOTTA,
                                     hovertemplate="%{x} minutes · %{y:,} movies<extra></extra>"))
        fig.update_xaxes(title="Runtime (minutes)")
        fig.update_yaxes(title="Movies")
        plot(fig)
        st.caption(f"The median movie runs {minutes.median():g} minutes. Each bar covers ten minutes.")
    with right:
        st.subheader("Seasons per TV show", anchor=False)
        seasons = df.seasons.value_counts().sort_index()
        fig = column_chart(seasons, FOREST, "Seasons")
        fig.update_yaxes(title="TV shows")
        plot(fig)
        st.caption(f"{seasons.get(1, 0):,} of the {seasons.sum():,} shows with a recorded season count have one season ({seasons.get(1, 0) / seasons.sum():.1%}).")


try:
    path = catalog_path()
    raw, cleaned, repairs = load_catalog(path, path.stat().st_mtime_ns)
except FileNotFoundError as error:
    st.error(str(error))
    st.stop()

prep, charts = st.tabs(["Data Preprocessing", "Data Visualizations"])
with prep:
    preprocessing(raw, cleaned, repairs)
with charts:
    visualizations(cleaned)
