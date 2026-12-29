from django.contrib import admin

# Register your models here.
from .models import Dataset, DataArtifact

admin.site.register(Dataset)
admin.site.register(DataArtifact)