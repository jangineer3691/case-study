# Utility functions to identify header rows in a DataFrame based on common patterns.

import re

import pandas as pd
import numpy as np
import kagglehub
from kagglehub import KaggleDatasetAdapter

from pprint import pprint as pp

def _header_candidates(row:list):
        pattern = re.compile(
            r"id|identifier|index|key|date|time|uuid|case|record|officer|"
            r"token|name|slug|code|num|lat|lon|type|kind|category",
            re.IGNORECASE,
        )
        return [header for header in row if isinstance(header, str) and pattern.search(header)]

def _is_header_row(df, row_index=0, threshold=1):
    return len(_header_candidates(df.iloc[row_index, :].values)) > threshold


def infer_none(df):
    tokens = {"", "none", "null", "nan", "n/a", "na", "-", "--"}

    def normalize(value):
        if not isinstance(value, str):
            return value
        value = value.strip()
        return np.nan if value.casefold() in tokens else value

    return df.apply(lambda column: column.map(normalize))

def load_kaggle_dataframe(handle:str, file_path:str) -> pd.DataFrame:
    """Load a Kaggle dataset file into a pandas DataFrame."""
    df = kagglehub.dataset_load(
        KaggleDatasetAdapter.PANDAS,
        handle,
        file_path,
    )
    return df






