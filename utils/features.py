

import pandas as pd
import re


def is_numerical(s: pd.Series, threshold=0.95) -> bool:
    # remove nulls
    x = s.dropna()
    if x.empty:
        return False
    
    # try numeric conversion
    num = pd.to_numeric(x, errors="coerce")
    
    # ratio of values that are valid numbers
    ratio = num.notna().mean()
    return ratio >= threshold

def is_categorical(s: pd.Series, threshold=0.90) -> bool:
    # remove nulls
    x = s.dropna()
    if x.empty:
        return False
    
    # ratio of unique values to total values
    ratio = x.nunique() / len(x)
    return ratio <= threshold

def is_textual(s: pd.Series, avg_len_threshold=30) -> bool:
    # remove nulls
    x = s.dropna()
    if x.empty:
        return False

    # average length of strings
    avg_len = x.astype(str).str.len().mean()
    return avg_len >= avg_len_threshold

def is_binary(s: pd.Series) -> bool:
    # remove nulls
    x = s.dropna()
    if x.empty:
        return False
    
    # check if there are only two unique values
    return x.nunique() == 2

def is_identifier(s: pd.Series, unique_ratio_threshold=0.99) -> bool:
    # remove nulls
    x = s.dropna()
    if x.empty:
        return False
    
    # ratio of unique values to total values
    ratio = x.nunique() / len(x)
    return ratio >= unique_ratio_threshold




