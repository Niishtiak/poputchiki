from decimal import Decimal,InvalidOperation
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


    departure_city_from_url = url_params.get("departure_city")
    clean_departure_city = (departure_city_from_url or "").strip()
    if clean_departure_city:
        trips = trips.filter(departure_city__icontains=clean_departure_city)

    arrival_city_from_url = url_params.get("arrival_city")
    clean_arrival_city = (arrival_city_from_url or "").strip()
    if clean_arrival_city:
        trips = trips.filter(arrival_city__icontains=clean_arrival_city)

    max_price_from_url = url_params.get("max_price")
    clean_max_price_text = (max_price_from_url or "").strip()
    if clean_max_price_text:
        try:
            max_price_number = Decimal(clean_max_price_text.replace(",","."))
            trips = trips.filter(seat_price__lte=max_price_number)
        except InvalidOperation:
            pass

    min_seats_from_url = url_params.get("min_seats")
    clean_min_seats_text = (min_seats_from_url or "").strip()
    if clean_min_seats_text > 0:
        try:
            min_seats_number = int(clean_min_seats_text)
            trips = trips.filter(available_seats__gte=min_seats_number)
        except ValueError:
            pass
    return trips

    




    
