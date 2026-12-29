from django.urls import path
from .views import IndexView, ActivityView, CensusView, LocationView, DataView, BusinessView

app_name = 'policing_equity'

urlpatterns = [
    path('', IndexView.as_view(), name='index'),
    path('data/', DataView.as_view(), name='data'),
    path('activity/', ActivityView.as_view(), name='activity'),
    path('census/', CensusView.as_view(), name='census'),
    path('location/', LocationView.as_view(), name='location'),
    path('business/', BusinessView.as_view(), name='business'),
]