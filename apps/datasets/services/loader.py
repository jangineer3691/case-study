import kagglehub
from kagglehub import KaggleDatasetAdapter


class Loader:

    @staticmethod
    def download(dataset):
        if dataset.provider == "kaggle":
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
    def load_kaggle_dataframe(handle:str, file:str):
        df = kagglehub.dataset_load(
            KaggleDatasetAdapter.PANDAS,
            handle,
            file,
        )
        return df

    @staticmethod
    def load_kaggle_file(handle:str, file:str):
        pass