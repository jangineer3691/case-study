from django.db import models

# Create your models here.
from core.models.process import Process as AbstractProcess
from core.models.relationship import Relationship as AbstractRelationship

from utils.icons import ICONS

class Kind(models.TextChoices):
    CUSTOM = 'custom', 'Custom'
    DATA = 'mining', 'Data Mining'
    ML = 'machine_learning', 'Machine Learning'
    MODEL = 'model', 'Data Modeling'
    FEATURE = 'feature', 'Feature Engineering'

class PredefinedProcesses(models.TextChoices):
    CRISP = 'crisp-dm', 'Cross-Industry Standard Process for Data Mining'


class Process(AbstractProcess):

    number = models.IntegerField(null=True, blank=True)
    kind = models.CharField(
        max_length=50,
        choices=Kind.choices,
        default=Kind.CUSTOM,
        help_text="The kind of the process."
    )
    description = models.TextField(null=True, blank=True)
    definition = models.SlugField(
        max_length=255,
        null=True,
        blank=True,
        choices=PredefinedProcesses.choices,
        help_text="The definition slug for the process."
    )
    data = models.ManyToManyField(
        'datasets.DataArtifact',
        related_name='processes',
        help_text="The data artifacts associated with this process."
    )
    icon = models.CharField(
        max_length=50,
        choices=ICONS,
        default='play',
        help_text="The icon representing the process."
    )


    @property
    def predefined(self) -> bool:
        return self.definition is not None


    @property
    def built(self) -> bool:
        return self.phases.exists() and self.phases.count() > 0 if hasattr(self, 'phases') else False

    @property
    def progress(self):
        # Implement the logic to calculate the progress of the process
        return 0  # Placeholder value, replace with actual calculation



