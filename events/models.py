from django.db import models
from django.db.models import Avg, Max, Min, Q


POSTER_FILENAMES = {
    "kaleo": "kaleo.jpg",
    "gorillaz": "gorillaz.jpg",
    "kanye west": "kanye-west.jpg",
    "стендап: орлов": "orlov.jpg",
    "стендап: аранова": "aranova.jpg",
    "стендап: лолаева": "lolaeva.jpg",
    "стендап: квашонкин": "kvashonkin.jpg",
    "стендап: айрапетов": "airapetov.jpg",
    "лебединое озеро": "swan-lake.jpg",
    "щелкунчик": "nutcracker.jpg",
    "жизель": "giselle.jpg",
    "the spirit of tengri": "spirit-of-tengri.jpg",
    "park live": "park-live.jpg",
    "oyu fest": "oyu-fest.jpg",
    "imagine dragons": "imagine-dragons.jpg",
    "artbat": "artbat.jpg",
    "хаски": "hasky.jpg",
    "hasky": "hasky.jpg",
}


class Organizer(models.Model):
    organizer_id = models.AutoField(
        primary_key=True,
    )

    email = models.EmailField(
        max_length=100,
        unique=True,
    )

    name = models.CharField(
        max_length=150,
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
    )

    description = models.TextField(
        blank=True,
        null=True,
    )

    class Meta:
        managed = False
        db_table = "organizers"
        ordering = ["name"]
        verbose_name = "Организатор"
        verbose_name_plural = "Организаторы"

    def __str__(self):
        return self.name


class Category(models.Model):
    category_id = models.AutoField(
        primary_key=True,
    )

    name = models.CharField(
        max_length=50,
        unique=True,
    )

    class Meta:
        managed = False
        db_table = "categories"
        ordering = ["name"]
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.name


class Venue(models.Model):
    venue_id = models.AutoField(
        primary_key=True,
    )

    name = models.CharField(
        max_length=150,
        unique=True,
    )

    address = models.CharField(
        max_length=200,
    )

    city = models.CharField(
        max_length=50,
        default="Алматы",
    )

    capacity = models.IntegerField(
        blank=True,
        null=True,
    )

    class Meta:
        managed = False
        db_table = "venues"
        ordering = ["city", "name"]
        verbose_name = "Площадка"
        verbose_name_plural = "Площадки"

    def __str__(self):
        return f"{self.name}, {self.city}"

    @property
    def full_address(self):
        return f"{self.city}, {self.address}"


class Event(models.Model):
    event_id = models.AutoField(
        primary_key=True,
    )

    title = models.CharField(
        max_length=200,
        unique=True,
    )

    event_date = models.DateField()

    event_time = models.TimeField()

    category = models.ForeignKey(
        Category,
        models.DO_NOTHING,
        db_column="category_id",
        related_name="events",
    )

    organizer = models.ForeignKey(
        Organizer,
        models.DO_NOTHING,
        db_column="organizer_id",
        related_name="events",
    )

    venue = models.ForeignKey(
        Venue,
        models.DO_NOTHING,
        db_column="venue_id",
        related_name="events",
    )

    description = models.TextField(
        blank=True,
        null=True,
    )

    class Meta:
        managed = False
        db_table = "events"
        ordering = ["event_date", "event_time"]
        verbose_name = "Мероприятие"
        verbose_name_plural = "Мероприятия"

    def __str__(self):
        return self.title

    @property
    def poster_filename(self):
        normalized_title = self.title.strip().lower()

        return POSTER_FILENAMES.get(
            normalized_title,
            "empty-ticket.svg",
        )

    @property
    def poster_path(self):
        filename = self.poster_filename

        if filename == "empty-ticket.svg":
            return "images/empty-ticket.svg"

        return f"posters/{filename}"

    @property
    def free_seats_count(self):
        annotated_value = getattr(
            self,
            "free_seats",
            None,
        )

        if annotated_value is not None:
            return annotated_value

        return self.event_seats.filter(
            status="free",
        ).count()

    @property
    def minimum_price(self):
        annotated_value = getattr(
            self,
            "min_price",
            None,
        )

        if annotated_value is not None:
            return annotated_value

        result = self.event_seats.filter(
            status="free",
        ).aggregate(
            value=Min("price"),
        )

        return result["value"]

    @property
    def maximum_price(self):
        annotated_value = getattr(
            self,
            "max_price",
            None,
        )

        if annotated_value is not None:
            return annotated_value

        result = self.event_seats.aggregate(
            value=Max("price"),
        )

        return result["value"]

    @property
    def average_rating(self):
        annotated_value = getattr(
            self,
            "avg_rating",
            None,
        )

        if annotated_value is not None:
            return annotated_value

        result = self.reviews.aggregate(
            value=Avg("rating"),
        )

        return result["value"]


class Seat(models.Model):
    seat_id = models.AutoField(
        primary_key=True,
    )

    venue = models.ForeignKey(
        Venue,
        models.DO_NOTHING,
        db_column="venue_id",
        related_name="seats",
    )

    row_number = models.CharField(
        max_length=10,
    )

    seat_number = models.CharField(
        max_length=10,
    )

    seat_category = models.CharField(
        max_length=30,
        blank=True,
        null=True,
    )

    class Meta:
        managed = False
        db_table = "seats"
        ordering = [
            "row_number",
            "seat_number",
        ]
        verbose_name = "Место"
        verbose_name_plural = "Места"

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "venue",
                    "row_number",
                    "seat_number",
                ],
                name="UQ_seats_place",
            ),
        ]

    def __str__(self):
        return (
            f"{self.venue.name}: "
            f"ряд {self.row_number}, "
            f"место {self.seat_number}"
        )


class EventSeat(models.Model):
    STATUS_FREE = "free"
    STATUS_RESERVED = "reserved"
    STATUS_SOLD = "sold"

    STATUS_CHOICES = [
        (STATUS_FREE, "Свободно"),
        (STATUS_RESERVED, "Зарезервировано"),
        (STATUS_SOLD, "Продано"),
    ]

    event_seat_id = models.AutoField(
        primary_key=True,
    )

    event = models.ForeignKey(
        Event,
        models.DO_NOTHING,
        db_column="event_id",
        related_name="event_seats",
    )

    seat = models.ForeignKey(
        Seat,
        models.DO_NOTHING,
        db_column="seat_id",
        related_name="event_seats",
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_FREE,
    )

    class Meta:
        managed = False
        db_table = "event_seats"
        ordering = [
            "seat__row_number",
            "seat__seat_number",
        ]
        verbose_name = "Место мероприятия"
        verbose_name_plural = "Места мероприятий"

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "event",
                    "seat",
                ],
                name="UQ_event_seats_event_seat",
            ),
        ]

    def __str__(self):
        return (
            f"{self.event.title}: "
            f"ряд {self.seat.row_number}, "
            f"место {self.seat.seat_number}"
        )

    @property
    def is_available(self):
        return self.status == self.STATUS_FREE


class Review(models.Model):
    review_id = models.AutoField(
        primary_key=True,
    )

    customer = models.ForeignKey(
        "accounts.Customer",
        models.DO_NOTHING,
        db_column="user_id",
        related_name="reviews",
    )

    event = models.ForeignKey(
        Event,
        models.DO_NOTHING,
        db_column="event_id",
        related_name="reviews",
    )

    rating = models.IntegerField()

    comment = models.TextField(
        blank=True,
        null=True,
    )

    review_date = models.DateField()

    class Meta:
        managed = False
        db_table = "reviews"
        ordering = ["-review_date"]
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "customer",
                    "event",
                ],
                name="UQ_reviews_user_event",
            ),
        ]

    def __str__(self):
        return (
            f"{self.event.title} — "
            f"{self.rating}/5"
        )