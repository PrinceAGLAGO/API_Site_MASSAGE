from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import IsAdminUser
from django.contrib.auth.models import User
from .serializers import UserSerializer


class ManagerProfileView(RetrieveAPIView):
    """
    Vue pour récupérer le profil du manager connecté.
    
    Uniquement accessible aux administrateurs.
    Retourne les informations de l'utilisateur authentifié.
    """
    permission_classes = [IsAdminUser]
    serializer_class = UserSerializer
    
    def get_object(self):
        """
        Retourne l'utilisateur actuellement authentifié.
        """
        return self.request.user
