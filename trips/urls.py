from django.urls import path
from . import views

app_name = "trips"
urlpatterns = [
    path("", views.trip_list, name="trip_list"),
    path("<int:pk>/", views.trip_detail, name="trip_detail"),
    path("create/", views.trip_create, name="trip_create"),
    path("<int:pk>/edit/", views.trip_update, name="trip_update"),
    path("<int:pk>/delete/", views.trip_delete, name="trip_delete"),
]