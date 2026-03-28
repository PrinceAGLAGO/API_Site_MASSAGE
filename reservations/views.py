from datetime import datetime, timedelta
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, AllowAny
from .models import Reservation
from .serializers import ReservationSerializer, ReservationAdminSerializer
from .throttling import ReservationThrottle
from massages.models import Massage


class ReservationViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des réservations.
    
    - Création publique avec throttling anti-spam
    - Administration réservée aux admins
    - Emails de confirmation automatiques
    - Gestion des créneaux disponibles
    """
    queryset = Reservation.objects.all()

    def get_queryset(self):
        """
        Filtre les réservations selon les permissions.
        Admins voient tout, public ne peut que créer.
        """
        if self.request.user.is_staff:
            return Reservation.objects.all().select_related('massage')
        return Reservation.objects.none()  # Public ne voit pas les réservations

    def get_permissions(self):
        """
        Définit les permissions selon l'action.
        """
        if self.action == 'create':
            permission_classes = [AllowAny]
        elif self.action == 'slots':
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAdminUser]
        return [permission() for permission in permission_classes]

    def get_throttles(self):
        """
        Applique le throttling uniquement sur la création.
        """
        if self.action == 'create':
            self.throttle_classes = [ReservationThrottle]
        return super().get_throttles()

    def get_serializer_class(self):
        """
        Retourne le serializer approprié selon le user.
        """
        if self.request.user.is_staff:
            return ReservationAdminSerializer
        return ReservationSerializer

    def perform_create(self, serializer):
        """
        Sauvegarde la réservation et envoie les emails de confirmation.
        """
        reservation = serializer.save()
        self._send_confirmation_emails(reservation)
        return reservation

    def _send_confirmation_emails(self, reservation):
        """
        Envoie les emails de confirmation au client et au manager.
        """
        # Email au client
        client_subject = "Confirmation de votre réservation de massage"
        client_message = f"""
        Bonjour {reservation.first_name} {reservation.last_name},
        
        Nous vous confirmons votre réservation :
        - Massage : {reservation.massage.name}
        - Date : {reservation.date}
        - Heure : {reservation.time_slot}
        - Durée : {reservation.massage.duration_min} minutes
        - Prix : {reservation.massage.price}€
        
        Nous vous attendons à l'adresse de l'institut.
        En cas d'annulation, merci de nous contacter au plus tard 24h à l'avance.
        
        Cordialement,
        L'équipe de l'institut
        """
        
        # Email au manager
        manager_subject = f"Nouvelle réservation - {reservation.full_name}"
        manager_message = f"""
        Nouvelle réservation enregistrée :
        
        Client : {reservation.full_name}
        Email : {reservation.email}
        Téléphone : {reservation.phone}
        Massage : {reservation.massage.name} ({reservation.massage.duration_min} min)
        Date : {reservation.date} à {reservation.time_slot}
        Prix : {reservation.massage.price}€
        Message : {reservation.message or 'Aucun'}
        
        Date de réservation : {reservation.created_at}
        """
        
        try:
            # Email client
            send_mail(
                client_subject,
                client_message,
                settings.DEFAULT_FROM_EMAIL,
                [reservation.email],
                fail_silently=False,
            )
            
            # Email manager
            send_mail(
                manager_subject,
                manager_message,
                settings.DEFAULT_FROM_EMAIL,
                [settings.MANAGER_EMAIL],
                fail_silently=False,
            )
            
            # Marquer comme envoyé
            reservation.confirmation_sent = True
            reservation.save(update_fields=['confirmation_sent'])
            
        except Exception as e:
            # Log l'erreur mais ne bloque pas la réservation
            print(f"Erreur envoi email: {e}")

    @action(detail=True, methods=['patch'], permission_classes=[IsAdminUser])
    def update_status(self, request, pk=None):
        """
        Action pour mettre à jour uniquement le statut d'une réservation.
        """
        reservation = self.get_object()
        new_status = request.data.get('status')
        
        if new_status not in ['pending', 'confirmed', 'cancelled']:
            return Response(
                {'error': 'Statut invalide'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        reservation.status = new_status
        reservation.save()
        
        serializer = self.get_serializer(reservation)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def slots(self, request):
        """
        Retourne les créneaux disponibles pour une date et un massage donnés.
        
        Paramètres :
        - date: YYYY-MM-DD (obligatoire)
        - massage_id: ID du massage (obligatoire)
        
        Retourne la liste des créneaux de 9h à 18h avec leur disponibilité.
        """
        # Validation des paramètres
        date_str = request.query_params.get('date')
        massage_id = request.query_params.get('massage_id')
        
        if not date_str or not massage_id:
            return Response(
                {'error': 'Les paramètres date et massage_id sont obligatoires'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Format de date invalide. Utilisez YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            massage = Massage.objects.get(id=massage_id, is_active=True)
        except Massage.DoesNotExist:
            return Response(
                {'error': 'Massage non trouvé ou inactif'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Vérifier que la date n'est pas dans le passé
        if target_date < timezone.now().date():
            return Response(
                {'error': 'La date ne peut pas être dans le passé'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Vérifier que ce n'est pas un dimanche
        if target_date.weekday() == 6:
            return Response(
                {'error': 'Les réservations ne sont pas possibles le dimanche'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Générer les créneaux de 9h à 18h
        slots = []
        current_time = 9  # 9h00
        end_time = 18    # 18h00
        
        while current_time < end_time:
            time_slot = f"{current_time:02d}:00"
            
            # Vérifier si le créneau est disponible
            is_available = self._check_slot_availability(
                target_date, 
                time_slot, 
                massage.duration_min
            )
            
            # Exclure les créneaux passés si c'est aujourd'hui
            if target_date == timezone.now().date():
                slot_datetime = datetime.combine(target_date, datetime.strptime(time_slot, '%H:%M').time())
                if slot_datetime <= timezone.now():
                    current_time += 1
                    continue
            
            slots.append({
                'time': time_slot,
                'available': is_available
            })
            
            current_time += 1
        
        return Response({'slots': slots})

    def _check_slot_availability(self, date, time_slot, duration_min):
        """
        Vérifie si un créneau est disponible en tenant compte de la durée du massage.
        """
        from datetime import datetime, timedelta
        
        # Convertir le time_slot en minutes
        slot_time = datetime.strptime(time_slot, '%H:%M').time()
        slot_minutes = slot_time.hour * 60 + slot_time.minute
        
        # Calculer combien de créneaux sont bloqués par la durée
        slots_needed = (duration_min + 59) // 60  # Arrondi supérieur
        
        # Vérifier chaque créneau nécessaire
        for i in range(slots_needed):
            check_time = slot_minutes + i * 60
            if check_time >= 18 * 60:  # Après 18h
                return False
            
            check_hour = check_time // 60
            check_minute = check_time % 60
            check_time_str = f"{check_hour:02d}:{check_minute:02d}"
            
            # Vérifier s'il y a une réservation confirmée ou en attente
            existing = Reservation.objects.filter(
                date=date,
                time_slot=check_time_str,
                massage__is_active=True
            ).exclude(status='cancelled').exists()
            
            if existing:
                return False
        
        return True
