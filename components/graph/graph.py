from ..base import Molecule
from django_components import register, Default

import json
import uuid
import numpy as np
import pandas as pd

import plotly
import plotly.graph_objects as go
import plotly.express as px
import networkx as nx
import tensorflow as tf
import keras

@register("graph")
class Graph(Molecule):
    '''
    Graph Component taking advantage of plotly graph and plotly-react
    '''

    template_name = "graph.html"
    css_file = "graph.css"
    js_file = "graph.js"
    component_name = 'graph'

    class Themes:
        DEFAULT = "plotly"
        WHITE = "plotly_white"
        DARK = "plotly_dark"
        SEABORN = "seaborn"
        PRESENTATION = "presentation"

    class Variants:
        DEFAULT = "plotly"
        SCATTER = "scatter"
        BAR = "bar"
        LINE = "line"
        PIE = "pie"
        HISTOGRAM = "histogram"
        BOX = "box"
        VIOLIN = "violin"

    class Defaults:
        theme = "plotly_white"
        variant = "scatter"


    def get_figure(self, variant, df, x,y, color=None, **kwargs):
        """
        Create a Plotly figure based on the provided arguments and keyword arguments.
        """
        # Example: Create a simple scatter plot
        if variant == self.Variants.SCATTER:
            print(f"Creating scatter plot with x={x}, y={y}, color={color}")
            fig = px.scatter(df, x=x, y=y, color=color, **kwargs)
        elif variant == self.Variants.BAR:
            fig = px.bar(df, x=x, y=y, color=color, **kwargs)
        elif variant == self.Variants.LINE:
            fig = px.line(df, x=x, y=y, color=color, **kwargs)
        elif variant == self.Variants.PIE:
            fig = px.pie(df, names=x, values=y, **kwargs)
        elif variant == self.Variants.HISTOGRAM:
            fig = px.histogram(df, x=x, color=color, **kwargs)
        elif variant == self.Variants.BOX:
            fig = px.box(df, x=x, y=y, color=color, **kwargs)
        elif variant == self.Variants.VIOLIN:
            fig = px.violin(df, x=x, y=y, color=color, **kwargs)
        return fig

    def get_graph_html(self,fig):
        """
        Convert a Plotly figure to HTML for rendering in the template.
        """

        fig.update_layout(
            template=self.Defaults.theme,
            autosize=True,
            margin=dict(l=0, r=0, t=0, b=0),
            paper_bgcolor="rgba(0,0,0,0)",  # outside plot area
            plot_bgcolor="rgba(0,0,0,0)",   # plot area
            legend=dict(x=0, y=1, xanchor="left", yanchor="top")
            )
        return fig.to_html(full_html=False, include_plotlyjs='cdn', config={'responsive': True})
    
    def get_template_data(self, args, kwargs, slots, context):

         # Load the iris dataset as a sample DataFrame
        data =  {
            "graph_id": kwargs.get("graph_id") or f"graph-{uuid.uuid4().hex}",
            "extra_class":kwargs.get("extra_class", ""),
            "variant": kwargs.get("variant", self.Defaults.variant),
            "df": kwargs.get("df"),
            "x": kwargs.get("x"),
            "y": kwargs.get("y"),
            "color": kwargs.get("color"),
            "size": kwargs.get("size"),
            "title": kwargs.get("title"),
        }

        fig = self.get_figure(
            variant=data["variant"],
            df=data["df"],
            x=data["x"],
            y=data["y"],
            color=data["color"],
            title=data["title"],
        )

        data["graph_html"] = self.get_graph_html(fig)


        return data

@register('simple-graph')
class SimpleGraph(Graph):

    def get_template_data(self, args, kwargs, slots, context):

         # Load the iris dataset as a sample DataFrame
        data =  {
            "graph_id": kwargs.get("graph_id") or f"graph-{uuid.uuid4().hex}",
            "extra_class":kwargs.get("extra_class", ""),
            "graph_html": kwargs.get("graph_html"),
            "color": kwargs.get("color"),
            "size": kwargs.get("size"),
            "title": kwargs.get("title"),
        }
        return data