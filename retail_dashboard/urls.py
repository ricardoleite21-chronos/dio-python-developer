from django.urls import path

from .views import api_summary, home

urlpatterns = [path("", home), path("api/summary", api_summary)]
