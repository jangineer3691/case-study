function resizePlotlyGraphs() {
    if (typeof Plotly === 'undefined') return;
    document.querySelectorAll('.plotly-graph-div').forEach(plot => {
        Plotly.Plots.resize(
            plot,
            {autosize: true}
        );
    });
}

document.addEventListener('DOMContentLoaded', () => {
    resizePlotlyGraphs();
    requestAnimationFrame(resizePlotlyGraphs);
});

// After images, CSS and fonts are loaded
window.addEventListener('load', () => {
    resizePlotlyGraphs();
    setTimeout(resizePlotlyGraphs, 100);
});

// Your existing tab handler
document.querySelectorAll('[role="tab"]').forEach(tab => {
    tab.addEventListener('shown.bs.tab', () => setTimeout(resizePlotlyGraphs, 100));
});
