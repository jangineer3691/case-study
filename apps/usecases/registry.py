from django.conf import settings

from django.apps import apps

from .models import Usecase
from pprint import pprint as pp

import os

def register(label:str):
    app_name = f"cases.{label}"
    if app_name is None:
        app_names = settings.USECASE_APPS
    else:
        app_names = [app_name]

    for app_name in app_names:
        print(app_name)
        if apps.is_installed(app_name):
            print(f"{app_name} is installed")

            config = next(
                config for config in apps.get_app_configs()
                if config.name == app_name
            )
            print(f"App config for usecase {app_name}: {config}")
            for key, value in vars(config).items():
                print(key, value)

            usecase, created = Usecase.objects.get_or_create(name=app_name, label=config.label)
            if created:
                print(f"Registered new usecase object for {app_name}.")
            else:
                print(f"Usecase for {config.label} already exists in registry.")

            pp(usecase.details())
            
        else:
            print(f"{app_name} is not installed")