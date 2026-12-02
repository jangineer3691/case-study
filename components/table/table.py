from ..base import Molecule
from django_components import register
import pandas as pd
import uuid

@register("table")
class Table(Molecule):
    template_name = "table.html"
    css_name = "table.css"
    js_name = "table.js"

    class Defaults:
        index = False
        header = True
        sticky = True
        data = {
        "Name": ["John", "Jane", "Doe"],
        "Age": [23, 29, 35],
        "City": ["New York", "London", "San Francisco"],
        }
        df = pd.DataFrame(data)

    def get_template_data(self, args, kwargs, slots, context):
        df = kwargs.get("data", self.Defaults.df)
        if df is None:
            raise ValueError("The 'df' argument must be provided and cannot be None.")
        if not isinstance(df, pd.DataFrame):
            raise ValueError("The 'df' argument must be a pandas DataFrame.")

        return {
            "id": kwargs.get("table_id", uuid.uuid4().hex[:8]),
            "columns": df.columns.tolist(),  # DataFrame columns
            "indices": df.index.tolist(),    # DataFrame index
            "rows": df.values.tolist(),  # DataFrame rows as list of lists,
            "extra_class": kwargs.get("extra_class", ""),
            "header_class": kwargs.get("header_class", ""),
            "body_class": kwargs.get("body_class", ""),
            "index": kwargs.get("index", self.Defaults.index),
            "header": kwargs.get("header", self.Defaults.header),
            "sticky": kwargs.get("sticky", self.Defaults.sticky),
        }

class FlexTable(Table):
    template_name = "layouts/flex.html"