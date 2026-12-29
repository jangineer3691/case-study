from django.db import models
from django.contrib.contenttypes.models import ContentType
from django.db.models import Q
from django.urls import reverse
# Create your models here.
from core.models.feature import PrimitiveType, ScaleNiveau, Engineering, Feature as AbstractFeature
from core.models.relationship import Dependency as AbstractDependency

from utils.icons import ICONS


import enum

class FeatureIcon(enum.Enum):
    DEFAULT = 'star'
    BINARY = 'file-binary'
    NUMERIC =  '123'
    CATEGORY = 'tag'
    TEXT = 'alphabet'
    GEO = 'geo-alt'
    TIME = 'clock-history'

class Feature(AbstractFeature):
    class Meta:
        verbose_name = "Feature"
        verbose_name_plural = "Features"

    source = models.URLField(max_length=255, null=True, blank=True)
    dataset = models.CharField(max_length=255, null=True, blank=True)
    file_path = models.CharField(max_length=255, null=True, blank=True)
    purpose = models.CharField(max_length=255, null=True, blank=True)
    source = models.ForeignKey(
        'datasets.DataArtifact',
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    active = models.BooleanField(default=False)

    icon = models.CharField(max_length=50, choices=ICONS, default='star')

    @property
    def completeness(self):
        pass

    @property
    def validity(self):
        pass

    @property
    def uniqueness(self):
        pass

    @property
    def consistency(self):
        pass

    def save(self, *args, **kwargs):
        if self.kind == 'numeric':
            self.icon = FeatureIcon.NUMERIC.value
        elif self.kind == 'categorical':
            self.icon = FeatureIcon.CATEGORY.value
        elif self.kind == 'text':
            self.icon = FeatureIcon.TEXT.value
        elif self.kind == 'geo':
            self.icon = FeatureIcon.GEO.value
        elif self.kind == 'time':
            self.icon = FeatureIcon.TIME.value
        elif self.kind == 'binary':
            self.icon = FeatureIcon.BINARY.value
        else:
            self.icon = FeatureIcon.DEFAULT.value
        
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("features:detail", kwargs={"pk": self.pk})

    def get_update_url(self):
        return reverse("features:update", kwargs={"pk": self.pk})

    def get_delete_url(self):
        return reverse("features:delete", kwargs={"pk": self.pk})

    def get_list_url(self):
        return reverse("features:list")

class FeatureDependency(AbstractDependency):
    class Meta:
        verbose_name = "Dependency"
        verbose_name_plural = "Dependencies"

    supplier_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        related_name="my_dependencies_as_supplier",
        limit_choices_to=Q(app_label="features"),
    )

    client_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        related_name="my_dependencies_as_client",
        limit_choices_to=Q(app_label="features"),
    )