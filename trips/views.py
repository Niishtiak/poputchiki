from django.shortcuts import render
from django.core.paginator import Paginator
from .query_service import search_and_filters, sort_trips


def trip_list(request):
    filtered_trips = search_and_filters(request.GET)
    sorted_trips = sort_trips(request.GET, filtered_trips)
    paginator = Paginator(sorted_trips, 10)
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





