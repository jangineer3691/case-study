# apps/datasets/signals.py
from django.db import transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import DataArtifact


@receiver(post_delete, sender=DataArtifact, dispatch_uid="delete_data_artifact_file")
def delete_artifact_file(sender, instance, using, **kwargs):
    if instance.file:
        storage = instance.file.storage
        name = instance.file.name
        transaction.on_commit(lambda: storage.delete(name), using=using)