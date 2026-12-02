import csv
import os
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.datasets.registry import register, DATASETS


from django.conf import settings
from apps.datasets.models import Dataset


import random
from pprint import pprint as pp





class Command(BaseCommand):
    help = "List datasets on Kaggle HUB."

    def add_arguments(self, parser):
        parser.add_argument("--slug", type=str, help="Slug of the dataset to register")
        #parser.add_argument("--truncate", action="store_true", help="Delete existing data first")
        pass

    def handle(self, *args, **options):

        slug = options.get("slug",None)
        if not slug:
            self.stdout.write(self.style.NOTICE("No slug provided. Registering all datasets."))

        else:
            if slug not in [d["slug"] for d in DATASETS]:
                self.stdout.write(self.style.WARNING(f"Dataset with slug '{slug}' not found in registry."))
                raise CommandError(f"Dataset with slug '{slug}' not found in registry.")
            self.stdout.write(self.style.NOTICE(f"Registering dataset with slug '{slug}'"))
        register(slug=slug)