from django.apps import AppConfig

class DatasetsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.datasets'
    app_label = 'datasets'


    def ready(self):
        from . import signals
