from .component import Component
from django.db import models

class Entity(Component):

    class Meta:
        verbose_name = 'Entity'
        verbose_name_plural = 'Entities'
        abstract = True