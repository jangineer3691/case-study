from .base import BaseModel

from django.db import models

class Package(BaseModel):
    """
    A model representing a package of artifacts or documents.
    """
    class Meta:
        verbose_name = "Package"
        verbose_name_plural = "Packages"
        abstract = True
        ordering = ['-created_at']

    name = models.CharField(max_length=256, null=True, blank=True)
    description = models.TextField(
        null=True,
        blank=True,
        help_text="A brief description of the package."
    )
    parent = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='children',
        help_text="The parent package, if applicable."
    )



    def __str__(self):
        return self.name or f"Package {self.id}"

    def count_children(self):
        return self.children.count() if self.children.exists() else 0

    @property
    def count(self):
        return self.count_children()

    @property
    def elements(self):
        pass

