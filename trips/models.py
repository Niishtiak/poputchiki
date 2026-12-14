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
    departure_city = models.CharField("Город отправления",max_length=120)
    arrival_city = models.CharField("Город прибытия",max_length=120)
    departure_date = models.DateTimeField("Дата и время выезда")
    
    available_seats = models.PositiveSmallIntegerField("Свободные места",
    default=1,
    validators=(MinValueValidator(1, message="Нельзя указать меньше мест"),
                MaxValueValidator(30, message="Нельзя указать больше мест"),
                )
    )
    seat_price = models.DecimalField("Цена за место",max_digits=8, decimal_places=2)
    contact = models.CharField(max_length=100, verbose_name="Контакт водителя")
    comment = models.TextField("Комментарий к поездке", blank = True)
    created_at = models.DateTimeField("Дата создания",auto_now_add=True)

    def clean(self) -> None:
        super().clean()
        if(
            self.departure_city
            and self.arrival_city
            and self.departure_city.strip().lower() == self.arrival_city.strip().lower()
        ):
            raise ValidationError({"arrival_city":"Место назначения не может совпадать с местом выезда"})


    def __str__(self):
        return f"{self.departure_city} -> {self.arrival_city} ({self.departure_date})"

    class Meta:
        verbose_name = 'Поездка'
        verbose_name_plural = "Поездки"


    