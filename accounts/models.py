from django.db import models


class Customer(models.Model):
    user_id = models.AutoField(
        primary_key=True,
    )

    email = models.EmailField(
        max_length=100,
        unique=True,
    )

    full_name = models.CharField(
        max_length=100,
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
    )

    registration_date = models.DateField()

    class Meta:
        managed = False
        db_table = "users"
        ordering = ["full_name"]
        verbose_name = "Покупатель"
        verbose_name_plural = "Покупатели"

    def __str__(self):
        return f"{self.full_name} ({self.email})"

    @property
    def first_name(self):
        parts = self.full_name.strip().split()

        if not parts:
            return ""

        return parts[0]

    @property
    def initials(self):
        parts = self.full_name.strip().split()

        return "".join(
            part[0].upper()
            for part in parts[:2]
            if part
        )