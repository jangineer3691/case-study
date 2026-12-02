from logging import info
import os
from pathlib import Path
import pandas as pd
import re
import plotly.graph_objects as go

from utils.files import walk_dir, list_dir, list_files, list_dirs, get_files, get_directories

get_level = lambda root, path: root.replace(path, "").count(os.sep)

def build_filetree(root_path):
    """Convert directory structure to nested tree"""
    def process_directory(dir_path, root):
        items = []
        try:
            for item in sorted(dir_path.iterdir()):
                if item.is_dir():
                    
                    items.append({
                        'name': item.name,
                        'type': 'dir',
                        'children': process_directory(item, root),
                        'size': os.listdir(item).__len__(),
                        'path': str(item.relative_to(root)),
                        'parent': str(item.parent.relative_to(root)) if item.parent != root else '',
                        'level': get_level(str(item.parent), str(root)),
                    })
                else:
                    items.append({
                        'name': item.name,
                        'type': 'file',
                        'extension': item.suffix,
                        'size': item.stat().st_size,
                        'path': str(item.relative_to(root)),
                        'children': None,
                        'parent': str(item.parent.relative_to(root)) if item.parent != root else '',
                        'level': get_level(str(item.parent), str(root)),
                    })
        except PermissionError:
            pass
        return items

    root = Path(root_path)
    return {
        'name': 'root',
        'type': 'dir',
        'path': '',
        'size': 0,
        'children': process_directory(root, root)
    }


def get_directories_from_tree(filetree) -> pd.DataFrame:
    directories = []
    elements_per_directory = {}

    def traverse(node):
        if node['type'] == 'dir':
            directories.append(node)
            for child in node.get('children', []):
                traverse(child)

    traverse(filetree)
    df = pd.DataFrame(directories)
    if len(df) > 0:
        df['level'] = df['path'].apply(lambda x: len(Path(x).parent.parts) if len(x) > 0 else -1)
    return df.drop(columns=['children'], errors='ignore')

def get_files_from_tree(filetree) -> pd.DataFrame:
    files = []

    def traverse(node):
        if node['type'] == 'file':
            files.append(node)
        elif node['type'] == 'dir':
            for child in node.get('children', []):
                traverse(child)

    traverse(filetree)
    df = pd.DataFrame(files)
    if len(df) > 0:
        df['level'] = df['path'].apply(lambda x: len(Path(x).parent.parts) if len(x) > 0 else -1)
        df['meta'] = df['name'].apply(lambda x: 'meta' in x.lower())
    return df

def count_files_and_directories(filetree):
    files_count = 0
    directories_count = 0

    def traverse(node):
        nonlocal files_count, directories_count
        if node['type'] == 'file':
            files_count += 1
        elif node['type'] == 'dir':
            directories_count += 1
            for child in node.get('children', []):
                traverse(child)

    traverse(filetree)
    return files_count, directories_count



def categorize_files_by_extension(filetree):
    categories = {}

    def traverse(node):
        if node['type'] == 'file':
            ext = node['extension']
            if ext not in categories:
                categories[ext] = []
            categories[ext].append(node)
        elif node['type'] == 'dir':
            for child in node.get('children', []):
                traverse(child)

    traverse(filetree)
    return categories

def group_files_by_parent(filetree):
    grouped = {}

    def traverse(node):
        if node['type'] == 'file':
            parent = node.get('parent', '')
            if parent not in grouped:
                grouped[parent] = []
            grouped[parent].append(node)
        elif node['type'] == 'dir':
            for child in node.get('children', []):
                traverse(child)

    traverse(filetree)
    return grouped




def get_version(path):
    text = str(path).split('version')[-1]
    numbers = [int(n) for n in re.findall(r'\d+', text)]
    return numbers[0] if numbers else None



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

from pathlib import Path

def build_filetree_b(root_path):
    """Convert flat file list to nested tree structure"""
    tree = {'name': Path(root_path).name, 'type': 'dir', 'children': []}
    
    for item in Path(root_path).rglob('*'):
        parts = item.relative_to(root_path).parts
        current = tree
        
        for part in parts:
            # Find or create node
            matching = next(
                (c for c in current['children'] if c['name'] == part),
                None
            )
            if not matching:
                is_dir = item.is_dir() if part == parts[-1] else True
                matching = {
                    'name': part,
                    'type': 'dir' if is_dir else 'file',
                    'path': str(item.relative_to(root_path)) if part == parts[-1] else '',
                    'children': [] if is_dir else None
                }
                current['children'].append(matching)
            current = matching
    
    return tree



    





