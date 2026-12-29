import csv
import os
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError

from django.conf import settings

from pprint import pprint as pp

from apps.processes.models import Process
from apps.processes.services import ProcessService as Service



from apps.processes import registry

class Command(BaseCommand):
    help = "Initialize predefined processes from sregistry."

    def add_arguments(self, parser):
        parser.add_argument("--truncate", default=True, action="store_true", help="Delete existing data first")
        parser.add_argument("--definition", type=str, help="Specify the process definition to initialize")

    def handle(self, *args, **options):

        if options["truncate"]:
            self.stdout.write(f"Truncating existing usecases and datasets.")
            Process.objects.all().delete()

        self.stdout.write(f"Populating usecases from registry to DB.")
        for definition in registry.PREDEFINED_PROCESSES.values():
            if options["definition"] and definition.get('name') != options["definition"]:
                continue
            pp(definition)
            process, created = Process.objects.get_or_create(
                name=definition.get('name'),
                title=definition.get('title'),
                description=definition.get('description')
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created new process: {process.name}"))
            else:
                self.stdout.write(self.style.WARNING(f"Process already exists: {process.name}"))
