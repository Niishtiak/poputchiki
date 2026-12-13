from django.shortcuts import render, get_object_or_404, redirect
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required
from .forms import TripForm
from .models import Trip

def trip_list(request):
    trips = Trip.objects.select_related("driver").order_by("departure_date")
    return render(request, "trips/trip_list.html", {"trips": trips})

def trip_detail(request, pk):
    trip = get_object_or_404(Trip.objects.select_related("driver"), pk=pk)
    return render(request, "trips/trip_detail.html", {"trip": trip})

@login_required
def trip_create(request):
    if request.method == "POST":
        form = TripForm(request.POST)
        if form.is_valid():
            trip = form.save(commit=False)
            trip.driver = request.user
            trip.save()
            return redirect("trips:trip_detail", pk=trip.pk)
    else:
        form = TripForm()
    return render(request, "trips/trip_form.html", {"form": form, "is_edit": False})

@login_required
def trip_update(request, pk):
    trip = get_object_or_404(Trip, pk=pk)
    if trip.driver != request.user:
        raise PermissionDenied("Редактировать поездку можно только водителю")
    if request.method == "POST":
        form = TripForm(request.POST, instance=trip)
        if form.is_valid():
            form.save()
            return redirect("trips:trip_detail", pk=trip.pk)
    else:
        form = TripForm(instance=trip)
    return render(request, "trips/trip_form.html", {"form": form, "trip": trip, "is_edit": True})

@login_required
def trip_delete(request, pk):
    trip = get_object_or_404(Trip, pk=pk)
    if trip.driver != request.user:
        raise PermissionDenied("Удалить поездку может только водитель")
    if request.method == "POST":
        trip.delete()
        return redirect("trips:trip_list")
    return render(request, "trips/trip_confirm_delete.html", {"trip":trip})