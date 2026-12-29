"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

from django.conf import settings
from django.conf.urls.static import static


from core.views.base import IndexView, DataView
from core.views.auxiliary import ColorsView, IconsView

auxiliary = [
    path('colors/', ColorsView.as_view(), name='colors'),
    path('icons/', IconsView.as_view(), name='icons'),
]


urlpatterns = [
    path('admin/', admin.site.urls),
    path("", include("django_components.urls")),
    *auxiliary,

    path('', IndexView.as_view(), name='index'),
    path('usecase/', include('cases.policing_equity.urls')),
    path('data/', DataView.as_view(), name='data'),

    path('datasets/', include('apps.datasets.urls')),
    path('documents/', include('apps.documents.urls')),
    path('terms/', include('apps.terms.urls')),
    path('tasks/', include('apps.tasks.urls')),
    path('features/', include('apps.features.urls')),


]
if settings.DEBUG == True:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)