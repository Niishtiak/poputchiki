from django import forms
from django.utils import timezone
from .models import Trip

class TripForm(forms.ModelForm):
    class Meta:
        model = Trip
        fields = ["origin", "destination", "departure_at", "cntact", "seats"]

    def clean_departure_at(self):
        departure_at = self.cleaned_data["departure_at"]
        if departure_at <= timezone.now():
            raise forms.ValidationError("Дата выезда должна быть в будущем")
        return departure_at

    def clean(self):
        cleaned_data = super().clean()
        origin = cleaned_data.get("origin")
        destination = cleaned_data.get("destination")
        if origin and destination and origin.strip().lower() == destination.strip().lower():
            self.add_error("destination", "Место назначения не может совпадать с местом выезда")
        return cleaned_data