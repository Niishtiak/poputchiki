from django.db.models import Q
from .models import Trip

def search_and_filters(url_params,start_trips=None):
    trips = start_trips if start_trips is not None else Trip.objects.all()
    search_text_from_url = url_params.get("q")
    clean_search_text = (search_text_from_url or "").strip()
    if clean_search_text:
        trips = trips.filter(
            Q(departure_city__icontains=clean_search_text)
            |Q(arrival_city__icontains=clean_search_text)
            |Q(comment__icontains=clean_search_text)
        )
    return trips
