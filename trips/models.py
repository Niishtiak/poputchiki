from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError

class Trip(models.Model):
    driver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="trips",
        verbose_name="Водитель",
    )
    origin = models.CharField(max_length=50, verbose_name="Откуда")
    destination = models.CharField(max_length=50, verbose_name="Куда")
    departure_at = models.DateTimeField(verbose_name="Дата выезда")
    seats = models.PositiveIntegerField(
        default=1,
        validators=(
            MinValueValidator(1, message="Нельзя указать меньше мест"),
            MaxValueValidator(30, message="Нельзя указать больше мест"),
        ),
        verbose_name="Количество мест",
    )
    contact = models.CharField(max_length=100, verbose_name="Контакт водителя")

    def clean(self) -> None:
        super().clean()
        if self.origin.strip().lower() == self.destination.strip().lower():
            raise ValidationError({
                "destination": "Место назначения не может совпадать с местом выезда"
            })

    def __str__(self) -> str:
        return (f"{self.origin} -> {self.destination}, {self.departure_at}")