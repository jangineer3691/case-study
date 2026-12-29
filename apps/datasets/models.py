from apps.tasks.models import Kind
from core.models.base import BaseModel
from django.db import models

import uuid
from django.urls import reverse, reverse_lazy
from django.utils.text import slugify
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType


from core.models.package import Package as AbastractPackage
from core.models.artifact import Artifact as AbstractArtifact
from core.models.relationship import Dependency as AbstractDependency, Relationship as AbstractRelationship
from utils.icons import ICONS

from datetime import datetime

def get_upload_path(self, filename):
    model_name = self.__class__.__name__.lower()
    return f"datasets/{self.kind or 'other'}/{filename}_{datetime.now().strftime('%Y%m%d%H%M%S')}"

class FileFormat(models.TextChoices):
    PDF = 'pdf', 'Portable Document Format'
    TXT = 'txt', 'Text'
    CSV = 'csv', 'Comma-Separated Values'
    DOCX = 'docx', 'Microsoft Word Document'
    XLSX = 'xlsx', 'Microsoft Excel Spreadsheet'
    ZIP = 'zip', 'ZIP Archive'
    YML = 'yaml', 'Aint No Markup Language'
    XML = 'xml', 'Extensible Markup Language'

    @classmethod
    def get_all_formats(cls):
        return [choice.value for choice in cls]

class Source(models.TextChoices):
    KAGGLE = 'https://www.kaggle.com/datasets', 'Kaggle'
    UCI = 'https://archive.ics.uci.edu/datasets/', 'UCI'
    OPENML = 'https://www.openml.org/search?type=data', 'OpenML'
    KERAS = 'https://keras.io/api/datasets/', 'Keras'
    TENSORFLOW = 'https://www.tensorflow.org/datasets/catalog/overview', 'TensorFlow'

class Provider(models.TextChoices):
    KAGGLE = 'kaggle', 'KaggleHub'
    UCI = 'uci', 'UCI ML Repository'
    OPENML = 'openml', 'OpenML'
    KERAS = 'keras', 'Keras'
    TENSORFLOW = 'tensorflow', 'TensorFlow'

class Category(models.TextChoices):
    OTHER = 'other', 'Other'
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


class Dataset(AbastractPackage):
    """
    A model representing datasets.
    """
    class Meta:
        verbose_name = "Dataset"
        verbose_name_plural = "Datasets"
        ordering = ['-created_at']
    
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
        choices=Source.choices,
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

        if self.source and "kaggle" in self.source:
            self.provider = Provider.KAGGLE
        if self.provider == 'kaggle':
            self.provider = Provider.KAGGLE

        super().save(*args, **kwargs)


    def download(self):
        """
        Downloads the dataset from the source URL and caches it locally.
        Updates the `path` attribute with the local file path.
        Uses Kaggle Hub for downloading datasets if the source is from Kaggle.
        """
        pass

    def get_absolute_url(self):
        """Returns the absolute URL for the dataset detail view."""
        return reverse('datasets:detail', kwargs={'pk': self.pk})




class DataArtifact(AbstractArtifact):

    class Meta:
        verbose_name = "Artifact"
        verbose_name_plural = "Artifacts"

    class Flow(models.TextChoices):
        IN = 'input', 'Input'
        OUT = 'output', 'Output'

    class Kind(models.TextChoices):
        RAW = 'raw', 'Raw Data'
        CLEANED = 'cleaned', 'Cleaned Data'
        PROCESSED = 'processed', 'Processed Data'
        META = 'meta', 'Metadata'
        ANALYTICS = 'analytics', 'Analytics'
        PROTOCOL = 'protocol', 'Protocol'
        CONFIG = 'config', 'Configuration'
        OTHER = 'other', 'Other'

    dataset = models.ForeignKey(
        Dataset,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name='artifacts',
        help_text="The dataset this artifact belongs to."
    )

    kind = models.CharField(
        max_length=50,
        choices=Kind.choices,
        default=Kind.RAW,
        help_text="The kind of data artifact."
    )

    category = models.CharField(
        max_length=50,
        choices=Category.choices,
        default=Category.OTHER,
        help_text="The kind of document."
    )
    file = models.FileField(
        upload_to=get_upload_path,
        max_length=1024,
        null=True,
        blank=True,
        help_text="The file associated with the data set."
    )
    format = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        choices=FileFormat.choices,
    )
    title = models.CharField(
        max_length=255,
        help_text="The title of the document.",
        null=True,
        blank=True,
    )
    summary = models.TextField(
        null=True,
        blank=True,
        help_text="A brief summary or description of the document."
    )
    
    url = models.URLField(
        null=True,
        blank=True,
        help_text="The source URL of the document, if applicable."
    )
    icon = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        choices=ICONS,
        help_text="An optional icon representing the document."
    )
    flow = models.CharField(
        max_length=10,
        choices=Flow.choices,
        null=True,
        blank=True,
        help_text="The flow type for this data artifact."
    )


class DataDependency(AbstractDependency):

    class Meta:
        verbose_name = "Dependency"
        verbose_name_plural = "Dependencies"

    supplier_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        limit_choices_to={'model__in': ['dataset', 'dataartifact']},
        related_name='supplier_dependencies',
        help_text="The type of the supplier for this data dependency."
    )
    client_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        limit_choices_to={'model__in': ['dataset', 'dataartifact']},    
        related_name='client_dependencies',
        help_text="The type of the client for this data dependency."
    )

