from django import forms
from django.utils import timezone
from .models import Trip

class TripForm(forms.ModelForm):
    class Meta:
        model = Trip
        fields = ["departure_city", 
                  "arrival_city", 
                  "departure_date", 
                  "contact", 
                  "available_seats",
                  "seat_price",
                  "comment",
        ]

        widgets = {
            "departure_date": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["departure_date"].input_formats = [
            "%Y-%m-%dT%H:%M",
            "%Y-%m-%dT%H:%M:%S",
        ]

    def clean_departure_date(self):
        departure_date = self.cleaned_data["departure_date"]
        if departure_date <= timezone.now():
            raise forms.ValidationError("Дата выезда должна быть в будущем")
        return departure_date

    def clean(self):
        cleaned_data = super().clean()
        departure_city = cleaned_data.get("departure_city")
        arrival_city = cleaned_data.get("arrival_city")
        if departure_city and arrival_city and departure_city.strip().lower() == arrival_city.strip().lower():
            self.add_error("arrival_city", "Место назначения не может совпадать с местом выезда")
        return cleaned_data