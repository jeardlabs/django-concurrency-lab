from django.db import models
from django.conf import settings

class Consultant(models.Model):
    name = models.CharField(max_length=150)

    def __str__(self):
        return self.name

class AvailabilitySlot(models.Model):
    consultant = models.ForeignKey(
        Consultant,
        on_delete=models.PROTECT,
        related_name="availability_slots"
    )

    start_time = models.DateTimeField()
    end_time = models.DateTimeField()

    def __str__(self):
        return f"{self.consultant.name} - {self.start_time}"
    
class Appointment(models.Model):

    class Status(models.TextChoices):
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"

    slot = models.ForeignKey(
            AvailabilitySlot,
            on_delete=models.PROTECT,
            related_name="appointments"
    )

    patient = models.ForeignKey(
            settings.AUTH_USER_MODEL,
            on_delete=models.PROTECT,
            related_name="appointments"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.CONFIRMED
    )

    created_at = models.DateTimeField(auto_now_add=True)

    cancelled_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Appointment {self.id} - {self.status}"

