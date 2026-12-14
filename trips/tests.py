from datetime import timedelta
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import Trip
from .query_service import search_and_filters, sort_trips


User = get_user_model()


class TripModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="driver1", password="secret")
        self.base_date = timezone.now() + timedelta(days=1)

    def test_same_departure_and_arrival_city_raises_validation_error(self):
        trip = Trip(
            driver=self.user,
            departure_city="Минск",
            arrival_city=" минск ",
            departure_date=self.base_date,
            available_seats=3,
            seat_price=Decimal("15.00"),
            contact="+375291112233",
        )
        with self.assertRaises(ValidationError) as ctx:
            trip.full_clean()
        self.assertIn("arrival_city", ctx.exception.message_dict)

    def test_str_representation(self):
        trip = Trip(
            driver=self.user,
            departure_city="Минск",
            arrival_city="Гродно",
            departure_date=self.base_date,
            seat_price=Decimal("20.00"),
            contact="driver1_tg",
        )
        self.assertIn("Минск -> Гродно", str(trip))


class TripQueryServiceAndViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="driver2", password="secret")
        now = timezone.now()
        self.trip_cheap = Trip.objects.create(
            driver=self.user,
            departure_city="Минск",
            arrival_city="Брест",
            departure_date=now + timedelta(days=2),
            available_seats=4,
            seat_price=Decimal("12.00"),
            contact="111",
            comment="Еду через Барановичи",
        )
        self.trip_expensive = Trip.objects.create(
            driver=self.user,
            departure_city="Минск",
            arrival_city="Витебск",
            departure_date=now + timedelta(days=1),
            available_seats=2,
            seat_price=Decimal("25.00"),
            contact="222",
            comment="Комфорт, без остановок",
        )

    def test_search_by_query_q(self):
        result = search_and_filters({"q": "Барановичи"})
        self.assertEqual(list(result), [self.trip_cheap])

    def test_filter_max_price_and_min_seats(self):
        result = search_and_filters({"max_price": "15,00", "min_seats": "3"})
        self.assertEqual(list(result), [self.trip_cheap])

    def test_sort_by_price_asc(self):
        qs = Trip.objects.all()
        sorted_qs = sort_trips({"sort": "price_asc"}, qs)
        self.assertEqual(list(sorted_qs), [self.trip_cheap, self.trip_expensive])

    def test_trip_list_view_returns_200(self):
        url = reverse("trip_list")
        response = self.client.get(url, {"departure_city": "Минск"})
        self.assertEqual(response.status_code, 200)
        self.assertIn("trips", response.context)