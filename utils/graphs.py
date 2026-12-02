from plotly.io import to_html

def render_graph(fig):
    fig.update_layout(
        template="plotly_dark",
        autosize=True,
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="rgba(0,0,0,0)",  # outside plot area
        plot_bgcolor="rgba(0,0,0,0)",   # plot area
        legend=dict(x=0, y=1, xanchor="right", yanchor="top")
    )
    return to_html(fig, full_html=False, include_plotlyjs='cdn', config={'responsive': True})