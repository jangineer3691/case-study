from plotly.io import to_html
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from wordcloud import WordCloud
import numpy as np
import pandas as pd
from collections import Counter

from utils.colors import load_colors_from_css
df_colors = pd.DataFrame(load_colors_from_css())



LAYOUT_DEFAULT = {
    "template": "plotly_dark",
    "autosize": True,
    "margin": dict(l=25, r=25, t=25, b=25),
    "paper_bgcolor": "rgba(0,0,0,0)",  # outside plot area
    "plot_bgcolor": "rgba(0,0,0,0)",   # plot areas
}


def render_graph(fig):
    fig.update_layout(**LAYOUT_DEFAULT)
    return to_html(fig, full_html=False, include_plotlyjs='cdn', config={'responsive': True})



def create_treemap(names:list, parents:list, values:list=None):
    """
    Creates a treemap using the provided names, parents, and values.
    """
    fig = go.Figure(go.Treemap(
        labels = names,
        parents = parents,
        #values = values,
    ))
    fig.update_traces(marker=dict(cornerradius=5))
    return fig


def create_word_cloud(text, variant='image'):
    """
    Creates a word cloud using the provided text.
    """
    wc = WordCloud(width=800, height=400, background_color="white").generate(text)
    if variant == 'image':
        img = np.array(wc.to_image())  # RGB array
        fig = go.Figure(go.Image(z=img))
        fig.update_xaxes(visible=False)
        fig.update_yaxes(visible=False)
        return fig
    elif variant == 'interactive':
        counts = Counter(text.split())
        words, sizes, xs, ys, colors, freqs = [], [], [], [], [], []

        for (word, rel_freq), font_size, position, orientation, color in wc.layout_:
            words.append(word)
            sizes.append(font_size)
            xs.append(position[1] + font_size * len(word) * 0.3)
            ys.append(-(position[0] + font_size * 0.5))
            colors.append(color)
            freqs.append(counts[word])          # true raw count

        fig = go.Figure(go.Scatter(
            x=xs, y=ys,
            mode="text",
            text=words,
            textfont=dict(size=[s * 0.5 for s in sizes], color=colors),
            customdata=freqs,
            responsive=True,
            hovertemplate="%{text}<br>count: %{customdata}<extra></extra>",
        ))
        fig.update_xaxes(visible=False)
        fig.update_yaxes(visible=False)

        return fig

def create_bar_chart(data, labels):
    """
    Creates a bar chart using the provided data and labels.
    """
    fig = go.Figure(
        go.Bar(
            x=labels,
            y=data,
            marker_color=df_colors.hex[1:len(labels)*3:3].tolist(),
            marker_cornerradius=5
        ))
    return fig



