from .component import Component
from django.db import models

class Process(Component):
    """Model representing a process."""
    class Meta:
        verbose_name = 'Process'
        verbose_name_plural = 'Processes'
        abstract = True

    cycle = models.BooleanField(default=False)


    @property
    def process(self):
        return self.whole
    @property
    def phases(self):
        return self.parts.all() if hasattr(self, 'parts') and self.parts.exists() else []
    @property
    def is_phase(self):
        return self.whole is not None
    @property
    def length(self):
        return self.phases.count() if self.phases else 0
