from datetime import datetime, timedelta
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from trips.models import Trip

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

    def test_trip_list_opens_for_guest(self):
        response = self.client.get(reverse("trips:trip_list"))
        self.assertEqual(response.status_code, 200)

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