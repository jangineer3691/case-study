
from django.core.cache import cache
from django.contrib import messages
from django.shortcuts import redirect
from io import BytesIO
import pandas as pd
from utils import features


def load_cached_data(request, CACHE_KEY):
    cached_data = cache.get(CACHE_KEY)

    if cached_data is None:
        messages.error(request, "Cached dataset not found. Please load it again.")
        return redirect("datasets:default")
    try:
        data = pd.read_parquet(BytesIO(cached_data))
    except Exception as e:
        messages.error(request, f"Failed to load dataset: {e}")
        return redirect("datasets:default")
    messages.success(request, "Dataset loaded successfully.")

    return data