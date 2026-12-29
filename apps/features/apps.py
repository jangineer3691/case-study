from django.apps import AppConfig


class FeaturesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.features'
    app_label = 'features'
    verbose_name = 'Feature Engineering'
