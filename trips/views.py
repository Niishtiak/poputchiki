from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404, redirect
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required
from .forms import TripForm
from .models import Trip
from .query_service import search_and_filters, sort_trips

@login_required
def trip_list(request):
    queryset = Trip.objects.select_related("driver").all()
    queryset = search_and_filters(request.GET, queryset)
    queryset = sort_trips(request.GET, queryset)
    paginator = Paginator(queryset, 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    query_params = request.GET.copy()
    query_params.pop("page", None)
    pagination_query = query_params.urlencode()

    current_filters = {
        "q": request.GET.get("q", ""),
        "departure_city": request.GET.get("departure_city", ""),
        "arrival_city": request.GET.get("arrival_city", ""),
        "max_price": request.GET.get("max_price", ""),
        "min_seats": request.GET.get("min_seats", ""),
        "date_from": request.GET.get("date_from", ""),
        "date_to": request.GET.get("date_to", ""),
        "sort": request.GET.get("sort", ""),
    }

    return render(request,"trips/trip_list.html",
                  {"trips": page_obj.object_list,
                   "page_obj": page_obj,
                   "current_filters": current_filters,
                   "pagination_query": pagination_query,
                   },
                   )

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
    return render(request, "trips/trip_confirm_delete.html", {"trip":trip})