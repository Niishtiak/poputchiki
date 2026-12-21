from datetime import datetime, time 
from decimal import Decimal, InvalidOperation
from django.db.models import Q
from django.utils import timezone
from .models import Trip



def _parse_filter_datetime(raw_value, *, is_end: bool = False):
    text = (raw_value or "").strip()
    if not text:
        return None

    dt = None
    for fmt in ("%d.%m.%Y %H:%M", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M"):
        try:
            dt = datetime.strptime(text, fmt)
            break
        except ValueError:
            continue

    if dt is None:
        for fmt in ("%d.%m.%Y", "%Y-%m-%d"):
            try:
                parsed_date = datetime.strptime(text, fmt).date()
                dt = datetime.combine(parsed_date, time.max if is_end else time.min)  
                break
            except ValueError:
                continue

    if dt is None:
        try:
            dt = datetime.fromisoformat(text)
        except ValueError:
            return None

    if timezone.is_naive(dt):
        dt = timezone.make_aware(dt, timezone.get_current_timezone())
    return dt


def search_and_filters(url_params, start_trips=None):
    trips = (
        start_trips
        if start_trips is not None
        else Trip.objects.select_related("driver").all()
    )

    clean_search_text = (url_params.get("q") or "").strip() 
    if clean_search_text:
        trips = trips.filter(
            Q(departure_city__icontains=clean_search_text)
            | Q(arrival_city__icontains=clean_search_text)
            | Q(comment__icontains=clean_search_text)
        )

    clean_departure_city = (url_params.get("departure_city") or "").strip()  
    if clean_departure_city:
        trips = trips.filter(departure_city__icontains=clean_departure_city)

    clean_arrival_city = (url_params.get("arrival_city") or "").strip()  
    if clean_arrival_city:
        trips = trips.filter(arrival_city__icontains=clean_arrival_city)

    clean_max_price_text = (url_params.get("max_price") or "").strip()  
    if clean_max_price_text:
        try:
            max_price_number = Decimal(clean_max_price_text.replace(",", "."))
            trips = trips.filter(seat_price__lte=max_price_number)
        except InvalidOperation:
            pass

    clean_min_seats_text = (url_params.get("min_seats") or "").strip() 
    if clean_min_seats_text:
        try:
            min_seats_number = int(clean_min_seats_text)
            if min_seats_number > 0:
                trips = trips.filter(available_seats__gte=min_seats_number)
        except ValueError:
            pass

   
    date_from_value = _parse_filter_datetime(url_params.get("date_from"), is_end=False)
    if date_from_value is not None:
        trips = trips.filter(departure_date__gte=date_from_value)

    date_to_value = _parse_filter_datetime(url_params.get("date_to"), is_end=True)
    if date_to_value is not None:
        trips = trips.filter(departure_date__lte=date_to_value)

    return trips


ALLOWED_SORTS = {
    "price_asc": "seat_price",
    "price_desc": "-seat_price",
    "date_asc": "departure_date",
    "date_desc": "-departure_date",
}


def sort_trips(url_params, trips):
    clean_sort_key = (url_params.get("sort") or "").strip()  
    order_field = ALLOWED_SORTS.get(clean_sort_key)
    if order_field:
        return trips.order_by(order_field, "id")
    return trips.order_by("departure_date", "id")