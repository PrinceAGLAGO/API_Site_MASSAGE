from django.contrib import admin
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """
    Administration des produits dans l'interface Django.
    """
    list_display = [
        'name', 'category', 'price', 'stock', 
        'in_stock', 'is_available', 'is_featured', 'created_at'
    ]
    list_filter = [
        'category', 'is_available', 'is_featured', 'created_at'
    ]
    search_fields = ['name', 'description', 'short_description', 'category']
    list_editable = ['price', 'stock', 'is_available', 'is_featured']
    readonly_fields = ['created_at', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'slug', 'category')
        }),
        ('Descriptions', {
            'fields': ('short_description', 'description')
        }),
        ('Tarification et stock', {
            'fields': ('price', 'stock', 'is_available')
        }),
        ('Mise en avant', {
            'fields': ('is_featured',)
        }),
        ('Médias', {
            'fields': ('image',)
        }),
        ('Métadonnées', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    ordering = ['-created_at', 'name']
    
    def in_stock(self, obj):
        """Affiche le statut du stock avec couleur."""
        return obj.stock > 0
    in_stock.short_description = "En stock"
    in_stock.boolean = True
