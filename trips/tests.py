from datetime import datetime, timedelta
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from trips.models import Trip
from trips.query_service import search_and_filters, sort_trips

User = get_user_model()


def future_dt(days=10):
    tz = timezone.get_current_timezone()
    dt = datetime.now() + timedelta(days=days)
    return timezone.make_aware(dt, tz) if timezone.is_naive(dt) else dt


class TripAccessTests(TestCase):
    def setUp(self):
        self.driver = User.objects.create_user(username="Wasya", password="777")
        self.other_user = User.objects.create_user(username="Wanya", password="666")
        self.trip = Trip.objects.create(
            driver=self.driver,
            departure_city="Минск",
            arrival_city="Пыталово",
            departure_date=future_dt(16),
            contact="Wasya777@max.com",
            available_seats=3,
            seat_price=10,
        )

    def test_trip_list_redirects_guest_to_login(self):
        response = self.client.get(reverse("trips:trip_list"))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response["Location"],
            f"{reverse('login')}?next={reverse('trips:trip_list')}",
    )

    def test_other_user_cant_edit_trip(self):
        self.client.force_login(self.other_user)
        response = self.client.get(reverse("trips:trip_update", args=[self.trip.pk]))
        self.assertEqual(response.status_code, 403)

    def test_other_user_cant_delete_trip(self):
        self.client.force_login(self.other_user)
        response = self.client.post(reverse("trips:trip_delete", args=[self.trip.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Trip.objects.filter(pk=self.trip.pk).exists())

    def test_form_rejects_same_departure_and_arrival_city(self):
        self.client.force_login(self.driver)
        dt_str = future_dt(5).strftime("%Y-%m-%dT%H:%M")
        response = self.client.post(
            reverse("trips:trip_create"),
            data={
                "departure_city": "Минск",
                "arrival_city": "минск",
                "departure_date": dt_str,
                "contact": "@Wasya777",
                "available_seats": 2,
                "seat_price": 15,
                "comment": "",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Trip.objects.count(), 1)


class TripModelAndQueryTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="driver", password="secret")
        self.trip_cheap = Trip.objects.create(
            driver=self.user,
            departure_city="Минск",
            arrival_city="Брест",
            departure_date=future_dt(2),
            available_seats=4,
            seat_price=Decimal("12.00"),
            contact="+375291112233",
            comment="Еду через Барановичи, WiFi",
        )
        self.trip_expensive = Trip.objects.create(
            driver=self.user,
            departure_city="Минск",
            arrival_city="Гродно",
            departure_date=future_dt(3),
            available_seats=1,
            seat_price=Decimal("25.00"),
            contact="+375294445566",
            comment="Без остановок",
        )

    def test_same_city_raises_validation_error(self):
        bad_trip = Trip(
            driver=self.user,
            departure_city="Минск",
            arrival_city=" минск ",
            departure_date=future_dt(1),
            available_seats=2,
            seat_price=Decimal("15.00"),
            contact="+375297778899",
        )
        with self.assertRaises(ValidationError) as ctx:
            bad_trip.full_clean()
        self.assertIn("arrival_city", ctx.exception.message_dict)

    def test_search_and_filters(self):
        self.assertEqual(list(search_and_filters({"q": "wifi"})), [self.trip_cheap])
        self.assertEqual(list(search_and_filters({"q": "Барановичи"})), [self.trip_cheap])
        self.assertEqual(
            list(search_and_filters({"max_price": "15,00", "min_seats": "3"})),
            [self.trip_cheap],
        )

    def test_sort_by_price_asc(self):
        sorted_qs = sort_trips({"sort": "price_asc"}, Trip.objects.all())
        self.assertEqual(list(sorted_qs), [self.trip_cheap, self.trip_expensive])