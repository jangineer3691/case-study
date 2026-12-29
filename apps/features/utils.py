import pandas as pd
import warnings
import re
import pandas.api.types as pt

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
            return "temporal"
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
        "is_identifier": bool(is_id),
        "is_numerical": bool(is_num),
        "is_categorical": bool(is_cat),
        "is_text": bool(is_text),
        "is_geo": bool(is_geo),
        "is_time": bool(is_time),
    }

def inspect_features(df: pd.DataFrame, **kw) -> pd.DataFrame:
    """Inspect all columns in DataFrame for potential feature characteristics"""
    return pd.DataFrame({c: _profile_column(df[c], **kw) for c in df.columns}).T.rename_axis("name").reset_index()


def infer_types(df: pd.DataFrame, inspection: pd.DataFrame) -> pd.DataFrame:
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