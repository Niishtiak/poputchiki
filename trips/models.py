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
    departure_city = models.CharField(max_length=120, verbose_name="Город отправления")
    arrival_city = models.CharField(max_length=120, verbose_name="Город прибытия")
    departure_date = models.DateTimeField(verbose_name="Дата выезда")
    available_seats = models.PositiveIntegerField(
        default=1,
        validators=(
            MinValueValidator(1, message="Нельзя указать меньше мест"),
            MaxValueValidator(30, message="Нельзя указать больше мест"),
        ),
        verbose_name="Свободные места",
    )
    seat_price = models.DecimalField(max_digits=8, decimal_places=2, verbose_name="Цена за место")
    contact = models.CharField(max_length=100, verbose_name="Контакт водителя")
    comment = models.TextField(blank=True, verbose_name="Комментарий к поездке")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    def clean(self) -> None:
        super().clean()
        if (self.departure_city and self.arrival_city
            and self.departure_city.strip().lower() == self.arrival_city.strip().lower()):
            raise ValidationError({
                "arrival_city": "Место назначения не может совпадать с местом выезда"
            })

    def __str__(self) -> str:
        return (f"{self.departure_city} -> {self.arrival_city}, {self.departure_date}")

    class Meta:
        verbose_name = 'Поездка'
        verbose_name_plural = "Поездки"