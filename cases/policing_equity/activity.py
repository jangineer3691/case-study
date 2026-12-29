import plotly.graph_objects as go
import plotly.express as px
from plotly.colors import qualitative


palette = px.colors.sequential.Inferno
import pandas as pd

import warnings

def plot_activity_over_time(df, datetime_column, category_column):
    """Plot incidents over time grouped by a specified category.

    Args:
        df (pd.DataFrame): The input DataFrame containing incident data.
        datetime_column (str): The name of the column containing datetime information.
        category_column (str): The name of the column containing category information.

    Returns:
        go.Figure: A Plotly Figure object representing the incidents over time.
    """
    data = df[[datetime_column, category_column]].copy()
    data[datetime_column] = pd.to_datetime(
        data[datetime_column], errors="coerce"
    )

    invalid = data[datetime_column].isna().sum()
    if invalid:
        warnings.warn(f"Excluded {invalid} rows with invalid or missing dates.")

    data = data.dropna(subset=[datetime_column])
    if data.empty:
        raise ValueError("No valid date/time values.")

    data[category_column] = (
        data[category_column].astype("string").fillna("Unknown")
    )
    categories = sorted(data[category_column].unique())
    colors = {
        category: palette[i % len(palette)]
        for i, category in enumerate(categories)
    }

    intervals = {
        "Year": "YS",
        "Month": "MS",
        "Week": "W-MON",
        "Day": "D",
    }

    fig = go.Figure()
    buttons = []
    traces_per_interval = len(categories)

    for interval_index, (label, frequency) in enumerate(intervals.items()):
        counts = (
            data.groupby(
                [
                    pd.Grouper(
                        key=datetime_column,
                        freq=frequency,
                        label="left",
                        closed="left",
                    ),
                    category_column,
                ],
                observed=True,
            )
            .size()
            .reset_index(name="count")
        )

        for category in categories:
            group = counts[counts[category_column] == category]

            fig.add_trace(go.Bar(
                x=group[datetime_column],
                y=group["count"],
                name=str(category),
                marker_color=colors[category],
                visible=(interval_index == 0),
                hovertemplate=(
                    "Period: %{x|%Y-%m-%d %H:%M}<br>"
                    "Activity: %{y}<extra>%{fullData.name}</extra>"
                ),
            ))

        visible = [False] * (len(intervals) * traces_per_interval)
        start = interval_index * traces_per_interval
        visible[start:start + traces_per_interval] = [True] * traces_per_interval

        buttons.append(dict(
            label=label,
            method="update",
            args=[
                {"visible": visible},
                {"title": f"Activities per {label.lower()} by {category_column}"},
            ],
        ))

    fig.update_layout(
        barmode="stack",
        title=f"Activity over time {category_column}",
        xaxis_title="Period start",
        yaxis_title="Number of activities",
        legend_title=category_column,
        updatemenus=[dict(buttons=buttons, x=1, y=1.15, xanchor="right")],
    )
    return fig


def plot_injury_over_time(data, datetime_column="INCIDENT_DATE", category_column="SUBJECT_INJURY", palette=px.colors.qualitative.Plotly):
    pass

