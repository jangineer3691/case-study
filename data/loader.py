import os
from pathlib import Path

import kagglehub
from kagglehub import KaggleDatasetAdapter

import pandas as pd
import numpy as np


def download(handle:str):
    """
    Download a Kaggle dataset given its owner and slug.
    Using cache as storage for downloaded datasets.

    Args:
        handle (str): The owner and slug of the dataset on Kaggle.

    Returns:
        str: The path to the downloaded dataset files.
    """
    path = kagglehub.dataset_download(handle)
    print("Path to dataset files:", path)
    return path

def load_dataframe(handle:str, file_path:str):
    df = kagglehub.dataset_load(
        KaggleDatasetAdapter.PANDAS,
        handle,
        file_path,
    )
    return df

