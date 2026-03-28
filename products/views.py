from rest_framework import viewsets, permissions
from rest_framework.permissions import IsAdminUser, IsAuthenticatedOrReadOnly
from .models import Product
from .serializers import ProductListSerializer, ProductDetailSerializer


class ProductViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des produits.
    
    - Lecture publique pour les produits disponibles
    - Écriture réservée aux administrateurs
    - Filtres par catégorie, featured et disponibilité
    """
    queryset = Product.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        """
        Filtre les produits selon les paramètres et permissions.
        """
        queryset = Product.objects.all()
        
        # Filtre par catégorie
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category__iexact=category)
        
        # Filtre par produits mis en avant
        featured = self.request.query_params.get('featured')
        if featured is not None:
            queryset = queryset.filter(is_featured=featured.lower() == 'true')
        
        # Filtre par disponibilité
        available = self.request.query_params.get('available')
        if available is not None:
            if available.lower() == 'true':
                queryset = queryset.filter(is_available=True, stock__gt=0)
            else:
                queryset = queryset.filter(is_available=False)
        
        # Non-admins ne voient que les produits disponibles
        if not self.request.user.is_staff:
            queryset = queryset.filter(is_available=True)
        
        return queryset

    def get_serializer_class(self):
        """
        Retourne le serializer approprié selon l'action.
        """
        if self.action == 'list':
            return ProductListSerializer
        return ProductDetailSerializer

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
