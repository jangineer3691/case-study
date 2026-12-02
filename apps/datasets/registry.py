from .models import Dataset
from django.contrib import messages

DATASETS = [
    {
    "name": "Data Science for Good",
    "description": "A Case Study focused on leveraging data science for social good with the purpose of measuring and monitoring social equity in law enforcement by executive agencies.",
    "provider": "https://www.kaggle.com/datasets/",
    "slug": "data-science-for-good",
    "owner": "center-for-policing-equity",
    "handle": "center-for-policing-equity/data-science-for-good",
    "source": "https://www.kaggle.com/datasets/center-for-policing-equity/data-science-for-good",
    "reference": "https://policingequity.org",
    },
]


def register(slug=None):
    if slug:
        datasets_to_register = [d for d in DATASETS if d["slug"] == slug]
    else:
        datasets_to_register = DATASETS
    for d in datasets_to_register:
        obj, created = Dataset.objects.get_or_create(
            name=d["name"],
            description=d["description"],
            provider=d["provider"],
            slug=d["slug"],
            owner=d["owner"],
            handle=d["handle"],
            source=d["source"],
            reference=d["reference"],
        )
        if created:
            print(f"Registered dataset: {obj.name}")
        else:
            print(f"Dataset already registered: {obj.name}")