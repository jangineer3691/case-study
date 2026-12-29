import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.io import to_html

from utils.colors import create_color_scale_discret, load_colors_from_css
df_colors = pd.DataFrame(load_colors_from_css())

class Visualizer:
    LAYOUT_DARK = {
        "template": "plotly_dark",
        "autosize": True,
        "margin": dict(l=25, r=25, t=25, b=25),
        "paper_bgcolor": "rgba(0,0,0,0)",  # outside plot area
        "plot_bgcolor": "rgba(0,0,0,0)",   # plot areas
    }

    @staticmethod
    def render_graph(fig):
        fig.update_layout(**Visualizer.LAYOUT_DARK)
        
        return to_html(fig, full_html=False, include_plotlyjs='cdn', config={'responsive': True})

    @staticmethod
    def get_color_scale_discret(df: pd.DataFrame, column: str):
        unique_values = df[column].unique()
        return create_color_scale_discret(unique_values, df_colors)
    
    @staticmethod
    def plot_box(df: pd.DataFrame, column: str):
        fig = px.box(
            df,
            y=column,
            title=f"Whisker Box Plot",
            
        )
        fig.update_layout(
            yaxis_title=column
        )
        return fig
    
    @staticmethod
    def plot_bar(df: pd.DataFrame, column: str):
        fig = px.bar(
            df,
            x=column,
            color=column,
            opacity=1,
            title=f"Bar Plot"
        )
        fig.update_layout(
            xaxis_title=column,
            yaxis_title="Count",
        )
        fig.update_traces(opacity=1, marker_opacity=1)
        return fig

    @staticmethod
    def figure_bar(df: pd.DataFrame, column: str):
        labels = df[column].unique()
        values = df[column].value_counts().values
        #colors = df_colors['hex'].iloc[:len(labels)*2:2]

        fig_bar = go.Figure(
            go.Bar(
                x=labels,
                y=values,
                #marker_color=colors,
                marker_cornerradius=10,
            )
        )
        return fig_bar
    
    @staticmethod
    def plot_pie(df: pd.DataFrame, column: str):
        fig = px.pie(
            df,
            names=column,
            title=f"Pie Chart",
            
            
        )
        fig.update_traces(textposition="inside", textinfo="percent")
        fig.update_layout(uniformtext=dict(minsize=12, mode="hide"))
        return fig


    @staticmethod
    def plot_hist(df: pd.DataFrame, column: str):
        fig = px.histogram(
            df,
            x=column,
            title=f"Histogram"
        )
        fig.update_layout(
            xaxis_title=column,
            yaxis_title="Count"

        )
        fig.update_xaxes(type="linear")
        return fig

    @staticmethod
    def plot_scatter(df: pd.DataFrame, x: str, y: str):
        fig = px.scatter(
            df,
            x=x,
            y=y,
            title=f"Scatter Plot"
        )
        fig.update_layout(
            xaxis_title=x,
            yaxis_title=y
        )
        return fig


    






