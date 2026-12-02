from core.models.base import BaseModel
from django.db import models

import uuid
from django.urls import reverse, reverse_lazy
from django.utils.text import slugify




class Provider(models.TextChoices):
    KAGGLE = 'https://www.kaggle.com/datasets', 'Kaggle'
    UCI = 'https://archive.ics.uci.edu/datasets/', 'UCI Machine Learning Repository'
    OPENML = 'https://www.openml.org/search?type=data', 'OpenML'
    KERAS = 'https://keras.io/api/datasets/', 'Keras'
    TENSORFLOW = 'https://www.tensorflow.org/datasets/catalog/overview', 'TensorFlow'


class Category(models.TextChoices):
    
    OBJECT = 'object_detection', 'Object Detection'
    TEXT = 'text', 'Text'
    LANGUAGE = 'translation', 'Language'
    IMAGE = 'image_classification', 'Image'
    AUDIO = 'audio', 'Audio'
    VIDEO = 'video', 'Video'
    STRUCTURED = 'structured_tabular', 'Structured/tabular'
    TIME = 'time_series', 'Time Series'
    CLUSTER = 'cluster', 'Clustering'
    REINFORCEMENT = 'reinforcement', 'Reinforcement Learning'
    DIMENSION = 'dimension_reduction', 'Dimension Reduction'
    ANOMALY = 'anomaly_detection', 'Anomaly Detection'
    CLASSIFICATION = 'classification', 'Classification'
    REGRESSION = 'regression', 'Regression'


class Dataset(BaseModel):
    """
    A model representing datasets.
    """
    class Meta:
        verbose_name = "Dataset"
        verbose_name_plural = "Datasets"
        ordering = ['-created_at']

    name = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        help_text="The name of the dataset."
    )
    
    description = models.TextField(
        null=True,
        blank=True,
        help_text="A brief description of the dataset."
    )
    provider = models.URLField(
        max_length=255,
        null=True,
        blank=True,
        choices=Provider.choices,
        help_text="The provider or source of the dataset."
    )
    category = models.CharField(
        max_length=50,
        choices=Category.choices,
        null=True,
        blank=True,
        help_text="The category of the dataset."
    )
    slug = models.SlugField(
        max_length=255,
        unique=True,
        null=True,
        blank=True,
        help_text="A URL-friendly identifier for the dataset."
    )
    owner = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        help_text="The owner or maintainer of the dataset."
    )
    handle = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        help_text="The handle or identifier for the dataset on the provider platform."
    )
    source = models.URLField(
        null=True,
        blank=True,
        help_text="The source URL of dataset, if applicable."
    )
    reference = models.URLField(
        null=True,
        blank=True,
        help_text="The reference URL for the dataset context, if applicable."
    )
    path = models.CharField(
        max_length=1024,
        null=True,
        blank=True,
        help_text="The file system path of the dataset, if cached."
    )
    icon = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        default='file-earmark-bar-graph',
        help_text="An optional icon representing the dataset."
    )

    @property
    def active(self):
        """Returns True if the dataset has a cached file path, False otherwise."""
        return self.path is not None and self.path != ''


    def save(self, *args, **kwargs):
        if not self.slug and self.name:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


    def download(self):
        """
        Downloads the dataset from the source URL and caches it locally.
        Updates the `path` attribute with the local file path.
        Uses Kaggle Hub for downloading datasets if the source is from Kaggle.
        """
        pass


