from .base import BaseModel
from django.db import models

class Activity(BaseModel):
    """Model representing an activity."""

    class Meta:
        verbose_name = "Activity"
        verbose_name_plural = "Activities"
        abstract = True

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    rank = models.PositiveIntegerField(blank=True, null=True, help_text="The rank of the activity within its process.")
    recurring = models.BooleanField(default=False, help_text="Indicates whether the activity is recurring.")
    multi = models.BooleanField(default=False, help_text="Indicates whether the activity can have multiple instances.")
    parallel = models.BooleanField(default=False, help_text="Indicates whether the activity can be executed in parallel with other activities.")
    parent = models.ForeignKey(
        'self',
        blank=True,
        null=True,
        on_delete=models.CASCADE,
        related_name='steps'
    )
    atomic = models.BooleanField(default=True, help_text="Indicates whether the activity is atomic (cannot be broken down into smaller steps).")

    def save(self, *args, **kwargs):
        if self.parent:
            self.atomic = False
        super().save(*args, **kwargs)


    
    
