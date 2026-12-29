from numpy import number

from .base import BaseModel
from django.db import models

class Process(BaseModel):
    """Model representing a process."""
    class Meta:
        verbose_name = 'Process'
        verbose_name_plural = 'Processes'
        abstract = True


    name = models.CharField(max_length=255, null=True, blank=True)
    cycle = models.BooleanField(default=False)

    process = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='phases'
    )
    predecessor = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='successors'
    )
    successor = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='predecessors'
    )
    


