# services.py
import pandas as pd
from pandas.api import types as pt
from django.db import transaction

from .models import Feature
from core.models.feature import PrimitiveType, Engineering
from .utils import inspect_features  # Adjust to the location of your inspection function

from pprint import pprint as pp

KIND_MAP = {
    "identifier": Feature.Kind.ID,
    "categorical": Feature.Kind.CATEGORY,
    "numerical": Feature.Kind.NUMERIC,
    "text": Feature.Kind.TEXT,
    "geo": Feature.Kind.GEO,
    "time": Feature.Kind.TIME,
}

class FeatureExtraction:
    @staticmethod
    def extract(data: pd.DataFrame, dataset: str, file_path: str):
        """Create missing feature records; preserve existing user-edited records."""
        if not dataset or not data.columns.is_unique:
            raise ValueError("A dataset name and unique column names are required.")

        inspection = inspect_features(data)
        pp(inspection)

        # Your earlier inspect() returns 'feature', not 'name'.
        if "name" not in inspection.columns:
            raise ValueError("Inspection must contain a 'name' column.")

        created_features = []

        with transaction.atomic():
            for _, row in inspection.iterrows():
                name = row["name"]
                series = data[name]
                is_numerical = row["is_numerical"] if "is_numerical" in row else False
                is_categorical = row["is_categorical"] if "is_categorical" in row else False
                is_text = row["is_text"] if "is_text" in row else False
                is_geo = row["is_geo"] if "is_geo" in row else False
                is_time = row["is_time"] if "is_time" in row else False

                if row["kind"] not in KIND_MAP:
                    raise ValueError(
                        f"Cannot map kind {row['kind']!r} for {name!r}; "
                        "review this column before importing."
                    )

                if pt.is_bool_dtype(series):
                    primitive = PrimitiveType.BOOLEAN
                    kind = Feature.Kind.BINARY
                elif pt.is_integer_dtype(series):
                    primitive = PrimitiveType.INTEGER
                    kind = KIND_MAP[row["kind"]]
                elif pt.is_float_dtype(series):
                    primitive = PrimitiveType.FLOAT
                    kind = KIND_MAP[row["kind"]]
                else:
                    # Text, categories, dates and numeric strings retain their
                    # currently stored representation.
                    primitive = PrimitiveType.STRING
                    kind = KIND_MAP[row["kind"]]
                    #scale = Feature.scale.ORDINAL if kind == Feature.Kind.CATEGORY else Feature.scale.CONTINUOUS

                feature, created = Feature.objects.get_or_create(
                    dataset=dataset,
                    file_path=file_path,
                    name=name,
                    is_numerical=bool(is_numerical),
                    is_categorical=bool(is_categorical),
                    is_lexical=bool(is_text),
                    is_geospatial=bool(is_geo),
                    is_temporal=bool(is_time),
                    defaults={
                        "kind": kind,
                        #"scale": Feature.scale.,
                        "primitive_type": primitive,
                        "data_type": str(series.dtype),
                        "raw": True,
                        "engineering": Engineering.EXTRACT,
                    },
                )
                if created:
                    created_features.append(feature)

        return created_features, inspection