from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone


class Appointment(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "En attente"
        CONFIRMED = "CONFIRMED", "Confirmé"
        CANCELLED = "CANCELLED", "Annulé"

    doctor = models.ForeignKey(
        'AccountApp.Doctor', on_delete=models.CASCADE, related_name='appointments'
    )
    patient = models.ForeignKey(
        'AccountApp.Patient', on_delete=models.CASCADE, related_name='appointments'
    )
    appointment_date = models.DateTimeField()
    reason = models.TextField()
    prescription = models.FileField(
        upload_to='prescriptions/',
        blank=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['pdf'],
                message="Seuls les fichiers PDF sont autorisés pour les ordonnances."
            )
        ]
    )
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )
    duration_minutes = models.PositiveIntegerField(default=30)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        super().clean()
        if self.appointment_date is None:
            return
        # création, OU la date a été modifiée
        modified_date = self._state.adding or not Appointment.objects.filter(
            pk=self.pk,
            appointment_date=self.appointment_date
        ).exists()
        if modified_date and self.appointment_date <= timezone.now():
            raise ValidationError(
                {'appointment_date': "La date du RDV doit être postérieure à la date actuelle."}
            )

    class Meta:
        ordering = ['appointment_date']
        constraints = [
            models.UniqueConstraint(
                fields=['doctor', 'appointment_date'],
                name='unique_doctor_appointment_date'
            )
        ]

    def __str__(self):
        return f"{self.patient} - {self.doctor} - {self.appointment_date}"