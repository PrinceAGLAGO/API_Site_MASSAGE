from django.contrib import admin
from .models import Massage


@admin.register(Massage)
class MassageAdmin(admin.ModelAdmin):
    """
    Administration des massages dans l'interface Django.
    """
    list_display = [
        'name', 'duration_min', 'price', 
        'is_active', 'created_at'
    ]
    list_filter = ['is_active', 'duration_min', 'created_at']
    search_fields = ['name', 'description', 'short_description']
    list_editable = ['is_active', 'price']
    readonly_fields = ['created_at', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('name', 'slug', 'is_active')
        }),
        ('Descriptions', {
            'fields': ('short_description', 'description', 'benefits')
        }),
        ('Tarification et durée', {
            'fields': ('duration_min', 'price')
        }),
        ('Médias', {
            'fields': ('image',)
        }),
        ('Métadonnées', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    ordering = ['name']
