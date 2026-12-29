from django.contrib import admin

# Register your models here.
from .models import Usecase, Actor

admin.site.register(Usecase)
admin.site.register(Actor)