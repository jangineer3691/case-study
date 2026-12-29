from apps.datasets.utils import _header_candidates, _is_header_row
import kagglehub
from kagglehub import KaggleDatasetAdapter
import pandas as pd
from ..models import DataArtifact, Dataset, Provider

import re
from pprint import pprint as pp

from io import BytesIO
from django.core.cache import cache


from django.core.files.base import ContentFile

class Loader:
    """Loader Service Component for managing datasets, including downloading, loading, caching, and artifact management."""

    

    class Defaults:
        CACHE_KEY = "data"
        CACHE_TIMEOUT = 60 * 60  # 1 hour

    @staticmethod
    def get(slug:str):
        """
        Secondary Usecase get a dataset model by its slug.
        """
        dataset = Dataset.objects.get(slug=slug)
        return dataset

    @staticmethod
    def create(datasource:dict):
        """
        Create a new dataset from the provided datasource dictionary.
        """
        slug = datasource.get("slug")
        dataset, created = Dataset.objects.get_or_create(slug=slug)
        if created:
            dataset.name = datasource.get("name", slug.capitalize())
            dataset.save()
            print(f"Created new dataset with slug: {slug}")
        else:
            print(f"Dataset with slug: {slug} already exists.")
        return dataset
    
    @staticmethod
    def list():
        """
        List all available dataset slugs.
        """
        return [dataset.slug for dataset in Dataset.objects.all()]
    
    @staticmethod
    def add(slug:str):
        """
        Add a new dataset by its slug if it doesn't exist.
        """
        dataset, created = Dataset.objects.get_or_create(slug=slug)
        if created:
            dataset.name = slug.capitalize()
            dataset.save()
            print(f"Added new dataset with slug: {slug}")
        else:
            print(f"Dataset with slug: {slug} already exists.")
        return dataset

    

    
    @staticmethod
    def download(dataset):
        if dataset.provider == Provider.KAGGLE:
            return Loader.download_kaggle_dataset(dataset.handle)
        raise ValueError(f"Unsupported provider: {dataset.provider}")


    @staticmethod
    def download_kaggle_dataset(handle:str):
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
    
    

    @staticmethod
    def load(dataset, file_path:str) -> pd.DataFrame:
        """Load data from dataset file and return as a pandas DataFrame."""
        if dataset.provider == Provider.KAGGLE:
            df = Loader.load_kaggle_dataframe(dataset.handle, file_path)

            if _is_header_row(df):
                pp("Secondary header row detected, updating DataFrame columns.")
                return df[1:]
            return df

        raise ValueError(f"Unsupported provider: {dataset.provider}")
    
    @staticmethod
    def load_kaggle_dataframe(handle:str, file_path:str) -> pd.DataFrame:
        """Load a Kaggle dataset file into a pandas DataFrame."""
        df = kagglehub.dataset_load(
            KaggleDatasetAdapter.PANDAS,
            handle,
            file_path,
        )
        return df


    @staticmethod
    def manifest(data:pd.DataFrame, file_path:str):
        """Import a dataset file into the system as a DataArtifact."""

        csv_data = data.to_csv(index=False).encode("utf-8")

        artifact = DataArtifact.objects.create(name=file_path)
        artifact.file.save(f"{file_path}", ContentFile(csv_data), save=True)
        
        return artifact

    

    @staticmethod
    def get_artifact(dataset_slug, file_path:str):
        """Get data artifact for dataset by slug and relative file_path on storage imports.

        Args:
            dataset_slug (str): The slug of the dataset.
            file_path (str): The relative file path of the artifact within the storage imports.

        Returns:
            DataArtifact: The corresponding data artifact object.
        """
        storage_name = f"datasets/{dataset_slug}/{file_path}"

        return DataArtifact.objects.get(
            dataset__slug=dataset_slug,
            file=storage_name,
        )

    @staticmethod
    def load_artifact(artifact):
        with artifact.file.open("rb") as file:
            df = pd.read_csv(file)
            return df
        
    @staticmethod
    def cache_data(data:pd.DataFrame, key:str = Defaults.CACHE_KEY, timeout:int = Defaults.CACHE_TIMEOUT):
        """Cache the dataset in memory for quick access."""
        cache_key = key
        try:
            buffer = BytesIO()
            data.to_parquet(buffer, index=False)
            cache.set(cache_key, buffer.getvalue(), timeout)
        except Exception as e:
            pp(f"Error caching dataset: {e}")

    @staticmethod
    def fetch_data(key:str = Defaults.CACHE_KEY) -> pd.DataFrame:
        """Fetch the dataset from cache if available, otherwise load it."""
        cache_key = key
        cached_data = cache.get(cache_key)
        if cached_data:
            buffer = BytesIO(cached_data)
            return pd.read_parquet(buffer)
        return pd.DataFrame()
            

    