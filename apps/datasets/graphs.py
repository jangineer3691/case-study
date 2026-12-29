import plotly.graph_objects as go
from utils.colors import create_color_scale_discret
import os
import pandas as pd

import plotly.express as px

def build_treemap(path):
    # Group by name and keep only the first occurrence of each#

    artifacts = []
    for root, dirs, files in os.walk(path):
        level = root.replace(path, "").count(os.sep)

        for d in dirs:
            artifacts.append([d, root, level, os.path.basename(root) if level > 0 else "",'dir', os.path.getsize(os.path.join(root, d)), os.path.join(root, d)])
        for f in files:
            artifacts.append([f, root, level, os.path.basename(root) if level > 0 else "", 'file', os.path.getsize(os.path.join(root, f)), os.path.join(root, f)])
    # structure elements for treemap
    df = pd.DataFrame(artifacts, columns=['name', 'root',  'level', 'parent','type', 'size', 'path'])        
    elements = df.drop_duplicates(subset=['name'], keep='first')
    if elements['path'].nunique() == len(elements['path']):
        print("All paths are unique.")
    else:
        raise ValueError("Duplicate paths found in the dataset.")
    
    names = elements['name'].fillna("").astype(str).tolist()
    parents = elements['parent'].fillna("").astype(str).tolist()
    types = elements['type'].fillna("").astype(str).tolist()
    values = elements['size'].fillna(0).astype(int).tolist() if 'size' in elements.columns else None

    # Validate hierarchy - ensure each name has only one parent
    name_parent_map = dict(zip(names, parents))
    
    # Check for conflicts
    conflicts = {}
    for name in set(names):
        parents_for_name = [p for n, p in name_parent_map.items() if n == name]
        if len(set(parents_for_name)) > 1:
            conflicts[name] = set(parents_for_name)
    
    if conflicts:
        print(f"Warning: Found ambiguous parent relationships: {conflicts}")
        # Keep only first occurrence
        seen = set()
        filtered_names, filtered_parents = [], []
        for n, p in zip(names, parents):
            if n not in seen:
                filtered_names.append(n)
                filtered_parents.append(p)
                seen.add(n)
        names, parents = filtered_names, filtered_parents

    fig = go.Figure(go.Treemap(
        labels = names,
        parents = parents,
        #values = values,
    ))
    fig.update_traces(marker=dict(cornerradius=5))
    return fig



