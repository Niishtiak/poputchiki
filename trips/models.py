from django.db import models


class Trip(models.Model):
    departure_city = models.CharField("Город отправления",max_length=120)
    arrival_city = models.CharField("Город прибытия",max_length=120)
    departure_date = models.DateTimeField("Дата и время выезда")
    seat_price = models.DecimalField("Цена за место",max_digits=8, decimal_places=2)
    available_seats = models.PositiveSmallIntegerField("Свободные места",default=1)
    comment = models.TextField("Комментарий к поездке", blank = True)
    created_at = models.DateTimeField("Дата создания",auto_now_add=True)

    def __str__(self):
        return f"{self.departure_city}  {self.arrival_city} ({self.departure_date})"

    class Meta:
        verbose_name = 'Поездка'
        verbose_name_plural = "Поездки"


    