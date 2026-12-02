from .base import BaseModel
from django.db import models

class Component(BaseModel):

    class Meta:
        verbose_name = 'Component'
        verbose_name_plural = 'Components'
        abstract = True

    name = models.CharField(max_length=100, null=True, blank=True)
    whole = models.ForeignKey(
        'self',
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        related_name='parts'
    )
    
    def __str__(self):
        return f"{self.name}"


