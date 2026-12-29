from logging import info
import os
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
import pandas.api.types as pt

import re

from datetime import date, datetime, time
from dateutil.parser import parse



get_level = lambda root, path: root.replace(path, "").count(os.sep) #in file tree depth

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
                        'level': 0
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



# Utility functions to identify header rows in a DataFrame based on common patterns.

def _header_candidates(row:list):
    """Identify potential header candidates in a row based on common patterns."""
    pattern = re.compile(
        r"id|identifier|index|key|date|time|uuid|case|record|officer|"
        r"token|name|slug|code|num|lat|lon|type|kind|category",
        re.IGNORECASE,
    )
    return [header for header in row if isinstance(header, str) and pattern.search(header)]

def _is_header_row(df, row_index=0, threshold=1):
    """Determine if a given row in the DataFrame is likely a header row based on header candidates."""
    return len(_header_candidates(df.iloc[row_index, :].values)) > threshold


def _identifier_candidates(df:pd.DataFrame):
    return [c for c in df.columns.tolist() if c.lower()=="id" or re.search(r"index|uuid|case|record|key|identifier|token|index|name|slug|code|num|number", c, re.I)]

def _geo_candidates(df:pd.DataFrame):
    return [c for c in df.columns.tolist() if re.search(r"lat|lon|latitude|longitude|altitude|geo|location|address|street|city|state|zip|zipcode|country|region|district|county", c, re.I)]

def _time_candidates(df:pd.DataFrame):
    return [c for c in df.columns.tolist() if re.search(r"time|date|timestamp|year|month|day|hour|minute|second|created|updated|age", c, re.I)]




def summarize(df:pd.DataFrame):
    """Describe the DataFrame by providing data types, missing values, completeness and count and unique as summary"""
    # df = self.data
    result = pd.DataFrame({
        "dtype": df.dtypes.astype(str).to_list(),
        "missing": df.isna().sum(),
        "completeness": df.notna().mean().mul(100).round(2)
    })
    summary = result.join(df.describe(include="all").T[["count", "top", "freq", "unique", ]], how="right")
    return summary





def _is_temporal(value):
    if isinstance(value, (date, datetime, time, np.datetime64)):
        return True

    if isinstance(value, str) and value.strip() and not value.strip().isdigit():
        try:
            parse(value)
            return True
        except (ValueError, OverflowError):
            return False

    return False


def temporal_candidates(df, sample_size=100, threshold=0.8):
    columns = []

    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            columns.append(col)
            continue

        sample = df[col].dropna().head(sample_size)
        if not sample.empty and sample.map(_is_temporal).mean() >= threshold:
            columns.append(col)

    return columns



# Inspection of features in data frame

ID_HINTS   = {"id", "uuid", "guid", "key", "index", "identifier", "token", "slug"}
GEO_HINTS  = {"lat", "lon", "lng", "latitude", "longitude", "geo", "location", "address",
              "street", "city", "state", "zip", "zipcode", "postcode", "country",
              "region", "district", "county"}
TIME_HINTS = {"time", "date", "datetime", "timestamp", "year", "month", "day", "hour",
              "minute", "second", "created", "updated"}

def _tokens(name) -> set:
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(name))      # camelCase trennen
    return {t for t in re.split(r"[^a-z0-9]+", s.lower()) if t}

def _num_ratio(x, sample=1000):
    x = x.head(sample)
    return pd.to_numeric(x, errors="coerce").notna().mean()

def _date_ratio(x, sample=1000):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return pd.to_datetime(x.head(sample), errors="coerce").notna().mean()

def _profile_column(s: pd.Series, thr=0.9, cat_ratio=0.3, cat_max=20, text_len=30) -> dict:
    name_tok = _tokens(s.name)
    x = s.dropna()
    n = len(x)
    nun = x.nunique() if n else 0
    ratio = nun / n if n else 0.0

    is_bool = pt.is_bool_dtype(s)
    is_strlike = pt.is_object_dtype(s) or pt.is_string_dtype(s) or isinstance(s.dtype, pd.CategoricalDtype)
    xs = x.astype(str) if is_strlike else None

    # Zeit: Dtype oder (Namenshinweis + parsebarer Inhalt)
    is_time = pt.is_datetime64_any_dtype(s) or (
        n > 0 and is_strlike and bool(name_tok & TIME_HINTS) and _date_ratio(xs) >= thr)

    # Numerisch: echtes numerisches Dtype oder numerische Strings
    is_num = n > 0 and not is_bool and not is_time and (
        pt.is_numeric_dtype(s) or (is_strlike and _num_ratio(xs) >= thr))

    is_int_like = is_num and (pt.is_integer_dtype(s) or
                              (pt.is_numeric_dtype(s) and (x % 1 == 0).all()) or is_strlike)

    # Identifier: Namenshinweis + (fast) eindeutig, keine kontinuierlichen Floats
    is_id = n > 1 and ratio >= 0.99 and not is_time and (
        bool(name_tok & ID_HINTS) and (not is_num or is_int_like))

    # Geo: Namenshinweis (nicht Identifier/Zeit)
    is_geo = bool(name_tok & GEO_HINTS) and not is_id and not is_time

    # Kategorial: Bool, wenig Ausprägungen oder niedriger Unique-Anteil
    is_cat = n > 0 and not is_id and not is_time and (
        is_bool
        or (not is_num and (nun <= cat_max or ratio <= cat_ratio))
        or (is_num and is_int_like and nun <= 10 and ratio <= 0.05))

    # Text: lange / mehrwortige Strings, nicht kategorial
    is_text = False
    if n > 0 and is_strlike and not is_num and not is_time and not is_id and not is_cat:
        is_text = xs.str.len().mean() >= text_len or xs.str.split().str.len().mean() >= 4

    # Haupttyp (Priorität)
    kind = next((k for k, f in [("identifier", is_id), ("time", is_time), ("geo", is_geo),
                                ("numerical", is_num and not is_cat), ("categorical", is_cat),
                                ("text", is_text)] if f), "other")

    def _get_actual_dtype():
        if is_id:
            return "object"
        if is_time:
            return "datetime"
        if is_num and not is_cat:
            return "float"
        if is_cat:
            return "category"
        if is_text:
            return "string"
        return "object"

    def _get_scale_niveau():
        if is_id:
            return "nominal"
        if is_time:
            return "interval"
        if is_geo:
            return "spatial"
        if is_num and not is_cat:
            return "ratio"
        if is_cat:
            return "nominal"
        if is_text:
            return "nominal"
        return "unknown"
    return {
        "raw_type": str(s.dtype),
        "infer_type": _get_actual_dtype(),
        "kind": kind,
        "scale": _get_scale_niveau(),
        "is_identifier": bool(is_id),
        "is_numerical": bool(is_num),
        "is_categorical": bool(is_cat),
        "is_text": bool(is_text),
        "is_geo": bool(is_geo),
        "is_time": bool(is_time),
    }

def inspect_data(df: pd.DataFrame, **kw) -> pd.DataFrame:
    """Inspect all columns in DataFrame for potential feature characteristics"""
    return pd.DataFrame({c: _profile_column(df[c], **kw) for c in df.columns}).T.rename_axis("name").reset_index()

def infer_nones(df):
        tokens = {"", "none", "null", "nan", "n/a", "na", "-", "--"}

        def normalize(value):
            if not isinstance(value, str):
                return value
            value = value.strip()
            return np.nan if value.casefold() in tokens else value

        return df.apply(lambda column: column.map(normalize))


def infer_types(df:pd.DataFrame, dtypes:dict):
    for column, dtype in dtypes.items():
        if column in df.columns:
            df[column] = df[column].astype(dtype, errors="ignore")
    return df

def infer_inspection(df: pd.DataFrame, inspection: pd.DataFrame) -> pd.DataFrame:
    """
    Return a converted copy based on the proposed inspection dtypes.
    Inspect the DataFrame and convert columns to the inferred dtypes.
    """

    if not df.columns.is_unique or not inspection["name"].is_unique:
        raise ValueError("Column names and inspection features must be unique.")

    types = inspection.set_index("name")["infer_type"]

    missing = df.columns.difference(types.index)
    if not missing.empty:
        raise ValueError(f"Missing inspection entries: {missing.tolist()}")

    result = df.copy()

    for column in result.columns:
        inferred_type = types[column]

        if inferred_type == "datetime":
            result[column] = pd.to_datetime(result[column], errors="raise")
        elif inferred_type == "float":
            result[column] = pd.to_numeric(
                result[column], errors="raise"
            ).astype("float64")
        elif inferred_type in ("object", "category", "string"):
            result[column] = result[column].astype(inferred_type)
        elif inferred_type != "object":
            raise ValueError(f"Unsupported type for {column}: {inferred_type}")

    return result

