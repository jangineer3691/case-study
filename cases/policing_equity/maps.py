import numpy as np
import pandas as pd
import plotly.express as px




def plot_map(df:pd.DataFrame, lat="LOCATION_LATITUDE", lon="LOCATION_LONGITUDE", features=None):
    if features is None:
        features = [
            "LOCATION_DISTRICT",
            "TYPE_OF_FORCE_USED",
            "SUBJECT_RACE",
            "SUBJECT_AGE",
            "SUBJECT_GENDER",
            "REASON_FOR_FORCE",
        ]

    plot_df = df.copy()
    plot_df[lat] = pd.to_numeric(plot_df[lat], errors="coerce")
    plot_df[lon] = pd.to_numeric(plot_df[lon], errors="coerce")

    plot_df = plot_df[
        plot_df[lat].between(-90, 90)
        & plot_df[lon].between(-180, 180)
        & ~((plot_df[lat] == 0) & (plot_df[lon] == 0))
    ].copy()

    if plot_df.empty:
        raise ValueError("No valid coordinates available.")

    center = {"lat": plot_df[lat].mean(), "lon": plot_df[lon].mean()}

    fig = None
    trace_ranges = {}
    coloraxes = {}

    for feature in features:
        if feature not in plot_df.columns:
            raise ValueError(f"Column not found: {feature}")

        data = plot_df.copy()
        numeric = (
            feature not in ["LOCATION_DISTRICT"]
            and pd.api.types.is_numeric_dtype(data[feature])
            and not pd.api.types.is_bool_dtype(data[feature])
        )

    if numeric:
        data[feature] = data[feature].replace([np.inf, -np.inf], np.nan)
        missing = data[feature].isna().sum()
        if missing:
            print(f"{feature}: {missing} rows omitted because values are missing.")
        data = data.dropna(subset=[feature])
        if data.empty:
            raise ValueError(f"No valid numeric values for {feature}.")
    else:
        data[feature] = data[feature].astype("string").fillna("Unknown")

    feature_fig = px.scatter_map(
        data,
        lat=lat,
        lon=lon,
        color=feature,
        center=center,
        zoom=10,
        height=600,
        width=800,
        map_style="open-street-map",
        color_discrete_sequence=px.colors.qualitative.Plotly,
        color_continuous_scale="Viridis",
    )
    feature_fig.update_traces(marker=dict(size=8))

    # Save the colorbar settings for numeric features.
    coloraxis = feature_fig.layout.coloraxis.to_plotly_json()
    coloraxis["showscale"] = numeric
    coloraxes[feature] = coloraxis

    if fig is None:
        fig = feature_fig
        start = 0
    else:
        start = len(fig.data)
        for trace in feature_fig.data:
            trace.visible = False
            fig.add_trace(trace)

    trace_ranges[feature] = range(start, len(fig.data))

    buttons = []
    for feature in features:
        visible = [False] * len(fig.data)
        for index in trace_ranges[feature]:
            visible[index] = True

        buttons.append(dict(
            label=feature,
            method="update",
            args=[
                {"visible": visible},
                {
                    "title": f"Entries by {feature}",
                    "legend.title.text": feature,
                    "coloraxis": coloraxes[feature],
                },
            ],
        ))

    fig.update_layout(
        title=f"Entries by {features[0]}",
        legend_title_text=features[0],
        coloraxis=coloraxes[features[0]],
        updatemenus=[dict(buttons=buttons, x=0, y=1.1)],
        uirevision="map",
    )
    return fig