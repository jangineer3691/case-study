from .base import BaseModel
from django.db import models

class Artifact(BaseModel):

    class Meta:
        verbose_name = 'Artifact'
        verbose_name_plural = 'Artifacts'
        abstract = True

    name = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return f"{self.name} (Artifact {self.pk})" if self.name else f"Artifact {self.pk}"
