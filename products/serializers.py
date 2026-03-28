import html
from rest_framework import serializers
from .models import Product


class ProductListSerializer(serializers.ModelSerializer):
    """
    Serializer réduit pour les listes de produits.
    Optimisé pour l'affichage dans les cards et listes.
    """
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'short_description', 
            'price', 'image', 'category', 'is_featured'
        ]

    def validate_short_description(self, value):
        """Nettoie les balises HTML de la description courte."""
        return html.escape(value)


class ProductDetailSerializer(serializers.ModelSerializer):
    """
    Serializer complet pour les détails d'un produit.
    Inclut la propriété in_stock.
    """
    in_stock = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'description', 'short_description',
            'price', 'stock', 'in_stock', 'image', 'category',
            'is_available', 'is_featured', 'created_at'
        ]
    
    def get_in_stock(self, obj):
        """Retourne True si le produit est en stock."""
        return obj.in_stock

    def validate_description(self, value):
        """Nettoie les balises HTML de la description."""
        return html.escape(value)

    def validate_short_description(self, value):
        """Nettoie les balises HTML de la description courte."""
        return html.escape(value)
