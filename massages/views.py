from rest_framework import viewsets, permissions
from rest_framework.permissions import IsAdminUser, IsAuthenticatedOrReadOnly
from .models import Massage
from .serializers import MassageSerializer, MassageListSerializer


class MassageViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des massages.
    
    - Lecture publique pour les massages actifs
    - Écriture réservée aux administrateurs
    - Filtre optionnel par statut actif
    """
    queryset = Massage.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        """
        Filtre les massages selon le statut et les permissions.
        Les admins voient tous les massages, le public ne voit que les actifs.
        """
        queryset = Massage.objects.all()
        
        # Filtre par statut actif si demandé
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        
        # Non-admins ne voient que les massages actifs
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_active=True)
        
        return queryset

    def get_serializer_class(self):
        """
        Retourne le serializer approprié selon l'action.
        - List : serializer réduit
        - Autres : serializer complet
        """
        if self.action == 'list':
            return MassageListSerializer
        return MassageSerializer

    def get_permissions(self):
        """
        Définit les permissions selon l'action.
        - Lecture : publique
        - Écriture : admin uniquement
        """
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.AllowAny]
        else:
            permission_classes = [IsAdminUser]
        return [permission() for permission in permission_classes]
