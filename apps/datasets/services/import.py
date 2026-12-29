from pathlib import Path

import kagglehub
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.datasets.models import Dataset, DataArtifact, FileFormat, Provider
from django.core.validators import validate_slug
from django.core.exceptions import ValidationError

class DataImport:
    """Service class (stateless) for handling data import operations."""



    @staticmethod
    def import_data(dataset: Dataset, file_path: Path, provider: Provider):
        """Imports data from the given file path into the specified dataset."""
        if not file_path.exists():
            raise CommandError(f"File not found: {file_path}")

        try:
            validate_slug(dataset.slug)
        except ValidationError as e:
            raise CommandError(f"Invalid dataset slug: {dataset.slug}") from e

        with transaction.atomic():
            artifact = DataArtifact.objects.create(
                dataset=dataset,
                provider=provider,
                file_format=FileFormat.CSV  # Assuming CSV for simplicity
            )
            with open(file_path, "rb") as f:
                artifact.file.save(file_path.name, File(f))
            artifact.save()

            