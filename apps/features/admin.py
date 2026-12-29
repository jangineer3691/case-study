from django.contrib import admin

# Register your models here.
from .models import Feature, FeatureDependency

admin.site.register(Feature)
admin.site.register(FeatureDependency)