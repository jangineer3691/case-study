from .base import BaseModel

from django.db import models






class Actor(BaseModel):

    class Meta:
        verbose_name = "Actor"
        verbose_name_plural = "Actors"
        abstract = True
        
    name = models.CharField(
        max_length=255,
        null=True,
        blank=True
        )
    description = models.TextField(null=True, blank=True)
    organization = models.BooleanField(default=False)
    role = models.CharField(
        max_length=255,
        null=True,
        blank=True
    )
 


    @property
    def anonymous(self) -> bool:
        return not bool(self.name) or self.name.strip() == ''