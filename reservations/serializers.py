import html
from rest_framework import serializers
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Reservation
from massages.models import Massage


class ReservationSerializer(serializers.ModelSerializer):
    """
    Serializer pour les réservations côté client.
    Validation complète des données et anti-doublon.
    """
    class Meta:
        model = Reservation
        fields = [
            'id', 'first_name', 'last_name', 'email', 'phone',
            'massage', 'date', 'time_slot', 'message', 'status',
            'created_at', 'updated_at', 'confirmation_sent'
        ]
        read_only_fields = ('status', 'created_at', 'updated_at', 'confirmation_sent')

    def validate_date(self, value):
        """Validation : date doit être dans le futur et pas un dimanche."""
        if value < timezone.now().date():
            raise serializers.ValidationError(
                "La date de réservation ne peut pas être dans le passé."
            )
        
        if value.weekday() == 6:  # Dimanche
            raise serializers.ValidationError(
                "Les réservations ne sont pas possibles le dimanche."
            )
        
        return value

    def validate_phone(self, value):
        """Validation : format du numéro de téléphone."""
        import re
        # Accepte chiffres, +, espaces, tirets
        if not re.match(r'^[\d\s\+\-]+$', value):
            raise serializers.ValidationError(
                "Le numéro de téléphone ne peut contenir que des chiffres, +, espaces et tirets."
            )
        
        # Nettoyer et vérifier la longueur
        clean_phone = re.sub(r'[^\d]', '', value)
        if len(clean_phone) < 8 or len(clean_phone) > 15:
            raise serializers.ValidationError(
                "Le numéro de téléphone doit contenir entre 8 et 15 chiffres."
            )
        
        return value

    def validate_email(self, value):
        """Validation : format email avec message français."""
        if not value or '@' not in value:
            raise serializers.ValidationError("Veuillez fournir une adresse email valide.")
        return value

    def validate_message(self, value):
        """Nettoie les balises HTML du message."""
        return html.escape(value)

    def validate(self, data):
        """Validation anti-doublon (massage, date, time_slot)."""
        massage = data.get('massage')
        date = data.get('date')
        time_slot = data.get('time_slot')
        
        if all([massage, date, time_slot]):
            # Vérifier l'existence d'une réservation identique
            existing = Reservation.objects.filter(
                massage=massage,
                date=date,
                time_slot=time_slot
            ).exclude(
                id=self.instance.id if self.instance else None
            ).first()
            
            if existing:
                raise serializers.ValidationError(
                    "Ce créneau est déjà réservé pour ce massage. "
                    f"Réservation existante : {existing.full_name} le {existing.date} à {existing.time_slot}"
                )
        
        return data


class ReservationAdminSerializer(serializers.ModelSerializer):
    """
    Serializer pour les réservations côté administration.
    Inclut les détails du massage et permet la modification du statut.
    """
    massage = serializers.SerializerMethodField()
    
    class Meta:
        model = Reservation
        fields = [
            'id', 'first_name', 'last_name', 'email', 'phone',
            'massage', 'date', 'time_slot', 'message', 'status',
            'created_at', 'updated_at', 'confirmation_sent'
        ]
    
    def get_massage(self, obj):
        """Retourne les informations du massage associé."""
        return {
            'id': obj.massage.id,
            'name': obj.massage.name,
            'duration_min': obj.massage.duration_min,
            'price': obj.massage.price
        }

    def validate_message(self, value):
        """Nettoie les balises HTML du message."""
        return html.escape(value)
