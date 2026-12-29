from .base import BaseModel

from django.db import models


class Usecase(BaseModel):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = "Usecase"
        verbose_name_plural = "Usecases"
        abstract = True