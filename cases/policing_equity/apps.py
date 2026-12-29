from django.apps import AppConfig


class UsecaseConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cases.policing_equity'
    app_label = 'policing_equity'
    reference = "https://policingequity.org"
    source = "https://www.kaggle.com/datasets/center-for-policing-equity/data-science-for-good"
    verbose_name = "Center for Policing Equity"
