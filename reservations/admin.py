from django.contrib import admin
from django.utils.html import format_html
from .models import Reservation


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    """
    Administration des réservations avec actions bulk.
    """
    list_display = [
        'full_name', 'email', 'phone', 'massage', 
        'date', 'time_slot', 'status', 'confirmation_sent', 
        'created_at'
    ]
    list_filter = [
        'status', 'date', 'massage', 'confirmation_sent'
    ]
    search_fields = [
        'first_name', 'last_name', 'email', 'phone'
    ]
    list_editable = ['status']
    readonly_fields = [
        'created_at', 'updated_at', 'confirmation_sent'
    ]
    ordering = ['-created_at']
    
    fieldsets = (
        ('Informations client', {
            'fields': ('first_name', 'last_name', 'email', 'phone')
        }),
        ('Détails de la réservation', {
            'fields': ('massage', 'date', 'time_slot', 'message')
        }),
        ('Statut et suivi', {
            'fields': ('status', 'confirmation_sent')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['confirm_reservations', 'cancel_reservations']
    
    def full_name(self, obj):
        """Affiche le nom complet du client."""
        return f"{obj.first_name} {obj.last_name}"
    full_name.short_description = "Nom complet"
    
    def confirm_reservations(self, request, queryset):
        """
        Action bulk pour confirmer plusieurs réservations.
        """
        count = queryset.update(status='confirmed')
        self.message_user(
            request, 
            f"{count} réservation(s) confirmée(s) avec succès."
        )
    confirm_reservations.short_description = "Confirmer les réservations sélectionnées"
    
    def cancel_reservations(self, request, queryset):
        """
        Action bulk pour annuler plusieurs réservations.
        """
        count = queryset.update(status='cancelled')
        self.message_user(
            request, 
            f"{count} réservation(s) annulée(s) avec succès."
        )
    cancel_reservations.short_description = "Annuler les réservations sélectionnées"
