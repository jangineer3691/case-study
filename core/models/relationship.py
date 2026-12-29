from .base import BaseModel

from django.db import models
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey



class Relationship(BaseModel):
    class Meta:
        verbose_name = "Relationship"
        verbose_name_plural = "Relationships"
        abstract = True

    
    reverse = models.BooleanField(default=False)


    @property
    def source(self) -> object:
        raise NotImplementedError("Subclasses must implement the 'source' property.")

    @property
    def target(self) -> object:
        raise NotImplementedError("Subclasses must implement the 'target' property.")

    @property
    def edges(self):
        return [self.source, self.target][::-1] if self.reverse else [self.source, self.target]
    
    def __str__(self):
        return "--->".join(map(str, self.edges))


    


class Dependency(BaseModel):
    class Meta:
        verbose_name = "Dependency"
        verbose_name_plural = "Dependencies"
        abstract = True


    stereotype = models.CharField(max_length=255, blank=True, null=True)

    supplier_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    supplier_id = models.PositiveIntegerField()
    supplier_object = GenericForeignKey("supplier_type", "supplier_id")

    client_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, related_name="client_type")
    client_id = models.PositiveIntegerField()
    client_object = GenericForeignKey("client_type", "client_id")


    @property
    def supplier(self):
        return self.supplier_object

    @property
    def client(self):
        return self.client_object

    
    def __str__(self):
        return f"{self.client} - - - >{ self.supplier}"