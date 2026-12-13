from datetime import datetime
from django.utils import timezone
from decimal import Decimal,InvalidOperation
from django.db.models import Q
from .models import Trip

def search_and_filters(url_params,start_trips=None):
    trips = (start_trips if start_trips is not None 
             else Trip.objects.select_related("driver").all()
            )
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
    if clean_min_seats_text:
        try:
            min_seats_number = int(clean_min_seats_text)
            if min_seats_number > 0:
                trips = trips.filter(available_seats__gte=min_seats_number)
        except ValueError:
            pass

    date_from_url = url_params.get("date_from")
    clean_date_from_text = (date_from_url or "").strip()
    if clean_date_from_text:
        try:
            date_from_value = datetime.fromisoformat(clean_date_from_text)
            if timezone.is_naive(date_from_value):
                date_from_value = timezone.make_aware(date_from_value, timezone.get_current_timezone())
            trips = trips.filter(departure_date__gte=date_from_value)
        except ValueError:
            pass

    date_to_url = url_params.get("date_to")
    clean_date_to_text = (date_to_url or "").strip()
    if clean_date_to_text:
        try:
            date_to_value = datetime.fromisoformat(clean_date_to_text)
            if timezone.is_naive(date_to_value):
                date_to_value = timezone.make_aware(date_to_value, timezone.get_current_timezone())
            trips = trips.filter(departure_date__lte=date_to_value)
        except ValueError:
            pass

    return trips

ALLOWED_SORTS = {
    "price_asc": "seat_price",
    "price_desc": "-seat_price",
    "date_asc": "departure_date",
    "date_desc": "-departure_date",
}

def sort_trips(url_params,trips):
    sort_key_from_url = url_params.get("sort")
    clean_sort_key = (sort_key_from_url or "").strip()
    order_field = ALLOWED_SORTS.get(clean_sort_key)
    if order_field:
        return trips.order_by(order_field,"id")
    return trips.order_by("departure_date","id")


    




    
