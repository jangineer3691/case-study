from .base import BaseModel

from django.db import models


class PrimitiveType(models.TextChoices):
    STRING = "string", "String"
    INTEGER = "integer", "Integer"
    FLOAT = "float", "Float"
    BOOLEAN = "boolean", "Boolean"
    NATURAL = "natural", "Unlimited Natural" 

class ScaleNiveau(models.TextChoices):
    NOMINAL = "nominal", "Nominal"
    ORDINAL = "ordinal", "Ordinal"
    INTERVAL = "interval", "Interval"
    RATIO = "ratio", "Ratio"

class Engineering(models.TextChoices):
    EXTRACT = "extract", "Extract"
    SPLIT = "split", "Split"
    INTERACTIVE = "interactive", "Interactive"
    DERIVED = "derived", "Derived"
    GENERIC = "generic", "Generic"


class Feature(BaseModel):

    class Kind(models.TextChoices):
        ID = "id", "Identifier"
        BINARY = "binary", "Binary"
        CATEGORY = "categorical", "Categorical"
        NUMERIC = "numeric", "Numeric"
        TEXT = "text", "Text"
        GEO = "geo", "Geospatial"
        TIME = "time", "Temporal"

    class Meta:
        verbose_name = "Feature"
        verbose_name_plural = "Features"
        abstract = True

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    primitive_type = models.CharField(max_length=255, choices=PrimitiveType.choices)
    data_type = models.CharField(max_length=255, null=True, blank=True, help_text="Data type for the feature in dateset.")
    scale = models.CharField(max_length=255, null=True, blank=True, choices=ScaleNiveau.choices, help_text="Scale niveau for features.")
    kind = models.CharField(max_length=255, null=True, blank=True, choices=Kind.choices)
    symetric = models.BooleanField(default=False)
    raw = models.BooleanField(default=False)
    is_numerical = models.BooleanField(default=False)
    is_categorical = models.BooleanField(default=False)
    is_lexical = models.BooleanField(default=False)
    is_geospatial = models.BooleanField(default=False)
    is_temporal = models.BooleanField(default=False)
    clean = models.BooleanField(default=False)
    validated = models.BooleanField(default=False)
    engineering = models.CharField(max_length=255, choices=Engineering.choices, default=Engineering.EXTRACT)



    def __str__(self):
        return self.name