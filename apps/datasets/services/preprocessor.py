import pandas as pd
import numpy as np

from ..utils import infer_nones, infer_types
class Preprocessor:

    @staticmethod
    def infer_nones(df):
        tokens = {"", "none", "null", "nan", "n/a", "na", "-", "--"}

        def normalize(value):
            if not isinstance(value, str):
                return value
            value = value.strip()
            return np.nan if value.casefold() in tokens else value

        return df.apply(lambda column: column.map(normalize))


    @staticmethod
    def infer_types(df:pd.DataFrame, dtypes:dict):
        for column, dtype in dtypes.items():
            if column in df.columns:
                df[column] = df[column].astype(dtype, errors="ignore")
        return df

    

    @staticmethod
    def parse_dates(df, date_columns: list):
        for column in date_columns:
            if column in df.columns:
                df[column] = pd.to_datetime(df[column], errors="coerce")
        return df

