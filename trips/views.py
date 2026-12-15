from django.shortcuts import render, get_object_or_404, redirect
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from .forms import TripForm
from .models import Trip
from .query_service import search_and_filters, sort_trips

@login_required
def trip_list(request):
    filtered_trips = search_and_filters(request.GET)
    sorted_trips = sort_trips(request.GET, filtered_trips)
    paginator = Paginator(sorted_trips, 5)
    page_number_from_url = request.GET.get("page")
    page_obj = paginator.get_page(page_number_from_url)
    query_params = request.GET.copy()
    query_params.pop("page", None)

    context = {
        "page_obj": page_obj,
        "trips": page_obj.object_list,
        "pagination_query": query_params.urlencode(),
        "current_filters": {
            "q": (request.GET.get("q") or "").strip(),
            "departure_city": (request.GET.get("departure_city") or "").strip(),
            "arrival_city": (request.GET.get("arrival_city") or "").strip(),
            "max_price": (request.GET.get("max_price") or "").strip(),
            "min_seats": (request.GET.get("min_seats") or "").strip(),
            "date_from": (request.GET.get("date_from") or "").strip(),
            "date_to": (request.GET.get("date_to") or "").strip(),
            "sort": (request.GET.get("sort") or "").strip(),
        },
    }

    return render(request, "trips/trip_list.html", context)

@login_required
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
    return render(request, "trips/trip_confirm_delete.html", {"trip": trip})