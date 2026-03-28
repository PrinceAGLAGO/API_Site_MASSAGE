import html
from rest_framework import serializers
from .models import Massage


class MassageSerializer(serializers.ModelSerializer):
    """
    Serializer complet pour le modèle Massage.
    Utilisé pour les opérations de détail, création et modification.
    """
    class Meta:
        model = Massage
        fields = [
            'id', 'name', 'slug', 'description', 'short_description',
            'duration_min', 'price', 'image', 'benefits', 
            'is_active', 'created_at'
        ]

    def validate_description(self, value):
        """Nettoie les balises HTML de la description."""
        return html.escape(value)

    def validate_benefits(self, value):
        """Nettoie les balises HTML des bénéfices."""
        return html.escape(value)


class MassageListSerializer(serializers.ModelSerializer):
    """
    Serializer réduit pour les listes de massages.
    Optimisé pour l'affichage dans les cards et listes.
    """
    class Meta:
        model = Massage
        fields = [
            'id', 'name', 'slug', 'short_description', 
            'duration_min', 'price', 'image'
        ]

    def validate_short_description(self, value):
        """Nettoie les balises HTML de la description courte."""
        return html.escape(value)
