"""Catalog counts and figures used by the visualization dashboard."""

import pandas as pd
import plotly.graph_objects as go

FOREST = "#273C35"
TERRACOTTA = "#924634"
SAGE = "#92AA9B"
PALETTE = [TERRACOTTA, FOREST, "#BF806B", "#52796D", SAGE]
CREAM = "#F0E8DA"
SAND = "#E4D9C8"
SECONDARY = "#536357"
RULE = "#BCAF98"
FONT = "Manrope, sans-serif"


def credit_counts(series):
    # Preserve row identity so repeated tags within one title count only once.
    tags = series.str.split(",").explode().str.strip().dropna()
    tags = tags[~tags.isin(["", "Unknown"])].rename("tag").reset_index()
    return tags.drop_duplicates()["tag"].value_counts()


def annual_counts(years):
    counts = years.dropna().astype(int).value_counts().sort_index()
    return counts.reindex(range(counts.index.min(), counts.index.max() + 1), fill_value=0)


def annual_chart(counts, color, axis):
    fig = go.Figure(go.Scatter(
        x=counts.index, y=counts, mode="lines", line=dict(color=color, width=3),
        hovertemplate="%{x:.0f} · %{y:,} titles<extra></extra>",
    ))
    fig.update_xaxes(title=axis, tickformat="d")
    fig.update_yaxes(title="Titles", rangemode="tozero")
    return fig


def horizontal_chart(counts, color):
    counts = counts.head(10).sort_values()
    fig = go.Figure(go.Bar(
        x=counts, y=counts.index, orientation="h", marker_color=color,
        text=counts, texttemplate="%{text:,}", textposition="outside", cliponaxis=False,
        hovertemplate="%{y} · %{x:,} titles<extra></extra>",
    ))
    fig.update_xaxes(title="Titles", range=[0, counts.max() * 1.28])
    fig.update_yaxes(type="category", showgrid=False)
    return fig


def column_chart(counts, color, axis):
    fig = go.Figure(go.Bar(
        x=counts.index.astype(str), y=counts, marker_color=color,
        hovertemplate="%{x} · %{y:,} titles<extra></extra>",
    ))
    fig.update_xaxes(type="category", title=axis)
    fig.update_yaxes(title="Titles")
    return fig


def style_figure(fig, height):
    fig.update_layout(
        template="none", height=height, autosize=True,
        margin=dict(l=4, r=14, t=10, b=8), bargap=0.29,
        paper_bgcolor=SAND, plot_bgcolor=SAND, colorway=PALETTE,
        font=dict(family=FONT, size=12, color=FOREST),
        hoverlabel=dict(bgcolor=FOREST, bordercolor=FOREST, font_family=FONT, font_color=CREAM),
        legend=dict(bgcolor=SAND, font_color=FOREST, orientation="h", x=0.5, xanchor="center",
                    y=fig.layout.legend.y if fig.layout.legend.y is not None else -0.08),
    )
    fig.update_xaxes(automargin=True, showgrid=False, zeroline=False, tickfont_color=SECONDARY, title_font_color=FOREST)
    fig.update_yaxes(automargin=True, gridcolor=RULE, zeroline=False, tickfont_color=SECONDARY, title_font_color=FOREST)
    return fig
