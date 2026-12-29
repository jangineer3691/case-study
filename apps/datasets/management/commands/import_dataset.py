from pathlib import Path

import kagglehub
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.datasets.models import Dataset, DataArtifact, FileFormat, Provider

from apps.datasets.registry import register, DATASETS
from django.core.validators import validate_slug
from django.core.exceptions import ValidationError

from django.conf import settings

class Command(BaseCommand):
    help = "Download a Kaggle dataset and import its files as data artifacts."

    def add_arguments(self, parser):
        parser.add_argument("--slug", required=True, help="Unique local dataset slug and identifier for dataset in kagglehub")

    def handle(self, *args, **options):
        slug = options.get("slug", None)
        if not slug:
            self.stdout.write(self.style.NOTICE("No slug provided."))
            raise CommandError("No slug provided.")

        self.stdout.write(self.style.NOTICE(f"Slug provided: '{slug}'"))
        try:
            dataset = Dataset.objects.get(slug=slug)
            self.stdout.write(self.style.NOTICE(f"Dataset found: '{dataset}'"))
        except Dataset.DoesNotExist:
            self.stdout.write(self.style.WARNING(f"Dataset with slug '{slug}' does not exist."))
            self.stdout.write(self.style.NOTICE(f"Attempting to register dataset with slug '{slug}'"))

            if slug not in [d["slug"] for d in DATASETS]:
                self.stdout.write(self.style.WARNING(f"Dataset with slug '{slug}' not found in registry."))
                raise CommandError(f"Dataset with slug '{slug}' not found in registry.")
            register(slug=slug)
            try:
                dataset = Dataset.objects.get(slug=slug)
                self.stdout.write(self.style.NOTICE(f"Dataset registered successfully: '{dataset}'"))
            except Dataset.DoesNotExist:
                raise CommandError(f"Failed to register dataset with slug '{slug}'")
        
        

        handle = dataset.handle
        parts = handle.split("/")
        if len(parts) != 2 or not all(parts):
            raise CommandError("Handle must have the form owner/dataset-slug.")

        # Validate before using the slug as a storage path component.
        

        try:
            validate_slug(slug)
        except ValidationError as exc:
            raise CommandError("Invalid local dataset slug.") from exc

        root = Path(kagglehub.dataset_download(handle)).resolve()
        if not root.is_dir():
            raise CommandError(f"Downloaded dataset directory not found: {root}")


        field = DataArtifact._meta.get_field("file")
        storage = field.storage
        valid_formats = set(FileFormat.get_all_formats())
        imported = skipped = 0

        for path in sorted(root.rglob("*")):
            if path.is_symlink():
                raise CommandError(f"Symbolic links are not supported: {path}")

            if not path.is_file():
                continue

            relative = path.relative_to(root).as_posix()
            storage_name = f"imports/datasets/{slug}/{relative}"

            if field.max_length and len(storage_name) > field.max_length:
                raise CommandError(
                    f"Storage path exceeds FileField max_length: {storage_name}"
                )

            existing = DataArtifact.objects.filter(
                dataset=dataset, file=storage_name
            )

            if existing.count() > 1:
                raise CommandError(f"Duplicate artifact records: {storage_name}")

            if existing.exists():
                if not storage.exists(storage_name):
                    raise CommandError(
                        f"Artifact exists but its file is missing: {storage_name}"
                    )
                skipped += 1
                continue

            if storage.exists(storage_name):
                raise CommandError(
                    f"File exists without an artifact; refusing to overwrite: "
                    f"{storage_name}"
                )

            extension = path.suffix.lower().lstrip(".")
            saved_name = None

            try:
                with path.open("rb") as source_file:
                    saved_name = storage.save(
                        storage_name,
                        File(source_file),
                        max_length=field.max_length,
                    )

                # Some storage backends rename files when a name is taken.
                if saved_name != storage_name:
                    raise CommandError(
                        f"Storage renamed {storage_name!r} to {saved_name!r}; "
                        "the original name cannot be preserved."
                    )

                with transaction.atomic():
                    DataArtifact.objects.create(
                        dataset=dataset,
                        name=path.name,  # Adjust if AbstractArtifact requires more fields.
                        title=path.name,
                        kind=DataArtifact.Kind.RAW,
                        format=extension if extension in valid_formats else None,
                        file=saved_name,
                    )

            except Exception:
                # The database transaction cannot roll back storage writes.
                if saved_name is not None:
                    storage.delete(saved_name)
                raise

            imported += 1

        self.stdout.write(self.style.SUCCESS(
            f"Dataset {dataset.slug}: {imported} imported, {skipped} skipped."
        ))