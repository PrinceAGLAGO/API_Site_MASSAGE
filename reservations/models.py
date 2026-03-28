from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from massages.models import Massage


class Reservation(models.Model):
    """
    Modèle représentant une réservation de massage.
    """
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('confirmed', 'Confirmée'),
        ('cancelled', 'Annulée'),
    ]

    id = models.AutoField(primary_key=True)
    first_name = models.CharField(max_length=100, verbose_name="Prénom")
    last_name = models.CharField(max_length=100, verbose_name="Nom")
    email = models.EmailField(verbose_name="Email")
    phone = models.CharField(max_length=20, verbose_name="Téléphone")
    massage = models.ForeignKey(
        Massage, 
        on_delete=models.PROTECT, 
        related_name='reservations',
        verbose_name="Massage"
    )
    date = models.DateField(verbose_name="Date de réservation")
    time_slot = models.TimeField(verbose_name="Créneau horaire")
    message = models.TextField(
        blank=True, 
        verbose_name="Message",
        help_text="Remarques éventuelles du client"
    )
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending',
        verbose_name="Statut"
    )
    confirmation_sent = models.BooleanField(
        default=False, 
        verbose_name="Email de confirmation envoyé"
    )
    created_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name="Date de création"
    )
    updated_at = models.DateTimeField(
        auto_now=True, 
        verbose_name="Date de modification"
    )

    class Meta:
        unique_together = ('massage', 'date', 'time_slot')
        ordering = ['date', 'time_slot']
        verbose_name = "Réservation"
        verbose_name_plural = "Réservations"

    def __str__(self):
        return f"{self.first_name} {self.last_name} — {self.date} {self.time_slot}"

    @property
    def full_name(self):
        """Retourne le nom complet du client."""
        return f"{self.first_name} {self.last_name}"

    def clean(self):
        """Validations personnalisées."""
        # Vérifier que la date n'est pas dans le passé
        if self.date and self.date < timezone.now().date():
            raise ValidationError("La date de réservation ne peut pas être dans le passé.")
        
        # Vérifier que ce n'est pas un dimanche
        if self.date and self.date.weekday() == 6:  # 6 = dimanche
            raise ValidationError("Les réservations ne sont pas possibles le dimanche.")
