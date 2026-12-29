import pandas as pd
import numpy as np
from datetime import date, datetime, time

import plotly.graph_objects as go
import plotly.express as px

from utils.colors import create_color_scale_discret
from ..utils import temporal_candidates, inspect_data


def _get_temporal(value):
    if isinstance(value, time):
        return value
    if isinstance(value, (str, date, datetime, np.datetime64)):
        return pd.to_datetime(value, errors="coerce")
    return None

def _is_zero_clock(value):
    if pd.isna(value):
        return False
    temporal = _get_temporal(value)
    if temporal is None:
        return False
    else:
        return temporal.hour == temporal.minute == temporal.second == 0



def _is_valid_coord(coord):
    if isinstance(coord, (tuple, list)) and len(coord) == 2:
        lat = coord[0]
        lon = coord[1]
        if -90 <= lat <= 90 and -180 <= lon <= 180:
            if lat != 0 or lon != 0:
                return True

    return False



    

class Validation:
    """Service component for validating pandas DataFrames and identifying invalid records based on missing values, zeros, and zero clock times."""
    @staticmethod
    def validate(data: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
        if data is None or data.empty:
            raise ValueError("DataFrame is empty or None")
        if not isinstance(data, pd.DataFrame):
            raise TypeError("Input is not a pandas DataFrame")

        result = Validation.validate_records(data)
        validation = pd.DataFrame(result)
        report = {
            "total_count": len(validation),
            "valid_count": validation["is_valid"].value_counts().get(True, 0),
            "invalid_count": validation["is_valid"].value_counts().get(False, 0),
            "valid_index": validation.loc[validation["is_valid"], "index"].tolist() if not validation.empty else [],
            "invalid_index": validation.loc[~validation["is_valid"], "index"].tolist() if not validation.empty else [],
            "validity": validation["validity"].mean() if not validation.empty else 0,

        }
        return validation, report

    @staticmethod
    def validate_records(data: pd.DataFrame, threshold: float = 0.75):
        variables = data.columns.tolist()
        
        
        result = []
        for index, row in data.iterrows():
            missing = row.isnull().sum()
            # check if temporal variables have zero clock time

            invalid = missing 
            valid = len(variables) - invalid
            validity = valid / len(variables) if len(variables) > 0 else 0


            if validity < threshold:
                print(f"Row {index} is invalid with validity {validity}")
            else:
                print(f"Row {index} is valid with validity {validity}")
            result.append({
                "index": index,
                "missing": missing,
                "invalid": invalid,
                "valid": valid,
                "validity": validity,
                "is_valid": validity >= threshold
            })
        return result

    @staticmethod
    def validate_time(x: pd.Series):
        time = pd.to_datetime(x, errors='coerce')
        for instance in time:
            if instance.hour == 0 and instance.minute == 0 and instance.second == 0:
                return False

        if time.dt.hour.eq(0).all() and time.dt.minute.eq(0).all() and time.dt.second.eq(0).all():
            return False
        return True

    

    @staticmethod
    def inspect(data: pd.DataFrame):
        return inspect_data(data)

    @staticmethod
    def plot_occurrences(df:pd.DataFrame):
        colors = create_color_scale_discret()[21:30]*10 # orange color palette repeated

        fig = go.Figure(
            data=[
                go.Bar(
                    name='count',
                    x=df.columns.tolist(),
                    y=df.count(), 
                    marker_color=colors,
                    
                    ),
                go.Bar(
                    name='missing',
                    x=df.columns.tolist(),
                    y=df.isna().sum(),
                    marker_color=create_color_scale_discret()[0],
                    marker_line_width=1,
                    marker_line_color=colors,
                    ),
                go.Bar(
                    name='unique',
                    x=df.columns.tolist(),
                    y=df.nunique(),
                    marker_color=colors,
                    marker_pattern_shape="-",
                    )
            ]
        )
        fig.update_layout(
            barmode='group',
            bargap=0.25, # gap between bars of adjacent location coordinates.
            bargroupgap=0.1, # gap between bars of the same location coordinate.
            xaxis_title='Variables',
            yaxis_title='Counts'

        )
        fig.update_traces(
            marker_cornerradius=10, selector=dict(type="bar"),
            )
        return fig


    @staticmethod
    def plot_completeness(df):
        missing = int(df.isna().sum().sum())
        complete = df.size - missing
        summary = pd.DataFrame({
            "status": ["Complete", "Missing"],
            "value": [complete, missing],
        })

        fig = px.pie(
            summary,
            names="status",
            values="value",
            color="status",
            hole=0.6,
            color_discrete_map={"Complete": "#66bb6a", "Missing": "#000000"},
            title="Data completeness",
        )
        fig.update_traces(textinfo="label+percent")
        return fig


    
   
