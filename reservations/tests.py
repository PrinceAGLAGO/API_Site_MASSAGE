from datetime import datetime, timedelta
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth.models import User
from massages.models import Massage
from .models import Reservation


class ReservationTests(TestCase):
    """
    Tests unitaires pour le système de réservations.
    Couvre tous les cas d'utilisation et validations.
    """
    
    def setUp(self):
        """Initialisation des données de test."""
        # Créer un massage de test
        self.massage = Massage.objects.create(
            name="Massage Test",
            slug="massage-test",
            description="Description du massage test",
            short_description="Massage test",
            duration_min=60,
            price="50.00",
            is_active=True
        )
        
        # Créer un utilisateur admin
        self.admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@test.com',
            password='admin123'
        )
        
        # Client API
        self.client = APIClient()
        
        # Données de réservation valides
        self.valid_reservation_data = {
            'first_name': 'Jean',
            'last_name': 'Dupont',
            'email': 'jean.dupont@test.com',
            'phone': '0612345678',
            'massage': self.massage.id,
            'date': (timezone.now() + timedelta(days=2)).strftime('%Y-%m-%d'),
            'time_slot': '10:00',
            'message': 'Première réservation'
        }

    def test_create_reservation_valid(self):
        """Test: Création d'une réservation valide → HTTP 201."""
        response = self.client.post('/api/reservations/', self.valid_reservation_data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Reservation.objects.count(), 1)
        
        reservation = Reservation.objects.first()
        self.assertEqual(reservation.first_name, 'Jean')
        self.assertEqual(reservation.last_name, 'Dupont')
        self.assertEqual(reservation.email, 'jean.dupont@test.com')
        self.assertEqual(reservation.status, 'pending')

    def test_create_reservation_duplicate_slot(self):
        """Test: Réservation sur créneau déjà pris → HTTP 400."""
        # Créer une première réservation
        Reservation.objects.create(
            first_name='Alice',
            last_name='Martin',
            email='alice@test.com',
            phone='0612345679',
            massage=self.massage,
            date=self.valid_reservation_data['date'],
            time_slot='10:00',
            status='pending'
        )
        
        # Tenter de créer une deuxième réservation sur le même créneau
        response = self.client.post('/api/reservations/', self.valid_reservation_data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Ce créneau est déjà réservé', response.data['non_field_errors'][0])

    def test_create_reservation_past_date(self):
        """Test: Réservation avec date passée → HTTP 400."""
        past_date = (timezone.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        self.valid_reservation_data['date'] = past_date
        
        response = self.client.post('/api/reservations/', self.valid_reservation_data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('La date de réservation ne peut pas être dans le passé', 
                     response.data['date'][0])

    def test_create_reservation_sunday(self):
        """Test: Réservation le dimanche → HTTP 400."""
        # Trouver le prochain dimanche
        today = timezone.now().date()
        days_until_sunday = (6 - today.weekday()) % 7 or 7
        sunday = today + timedelta(days=days_until_sunday)
        
        self.valid_reservation_data['date'] = sunday.strftime('%Y-%m-%d')
        
        response = self.client.post('/api/reservations/', self.valid_reservation_data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Les réservations ne sont pas possibles le dimanche', 
                     response.data['date'][0])

    def test_list_reservations_unauthorized(self):
        """Test: Accès liste réservations sans auth → HTTP 403."""
        # Créer quelques réservations
        Reservation.objects.create(
            first_name='Test',
            last_name='User',
            email='test@test.com',
            phone='0612345678',
            massage=self.massage,
            date=self.valid_reservation_data['date'],
            time_slot='10:00'
        )
        
        response = self.client.get('/api/reservations/')
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_list_reservations_admin_authorized(self):
        """Test: Accès liste réservations avec token admin → HTTP 200."""
        # Authentifier l'admin
        self.client.force_authenticate(user=self.admin_user)
        
        # Créer quelques réservations
        Reservation.objects.create(
            first_name='Test',
            last_name='User',
            email='test@test.com',
            phone='0612345678',
            massage=self.massage,
            date=self.valid_reservation_data['date'],
            time_slot='10:00'
        )
        
        response = self.client.get('/api/reservations/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_slots_endpoint_valid(self):
        """Test: Endpoint /api/reservations/slots/ avec paramètres valides → HTTP 200."""
        future_date = (timezone.now() + timedelta(days=2)).strftime('%Y-%m-%d')
        
        response = self.client.get(
            f'/api/reservations/slots/?date={future_date}&massage_id={self.massage.id}'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('slots', response.data)
        self.assertIsInstance(response.data['slots'], list)
        
        # Vérifier que tous les créneaux ont les bonnes propriétés
        for slot in response.data['slots']:
            self.assertIn('time', slot)
            self.assertIn('available', slot)
            self.assertIsInstance(slot['available'], bool)

    def test_slots_endpoint_missing_params(self):
        """Test: Endpoint slots sans paramètres → HTTP 400."""
        response = self.client.get('/api/reservations/slots/')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Les paramètres date et massage_id sont obligatoires', 
                     response.data['error'])

    def test_slots_endpoint_invalid_date(self):
        """Test: Endpoint slots avec date invalide → HTTP 400."""
        response = self.client.get(
            f'/api/reservations/slots/?date=invalid-date&massage_id={self.massage.id}'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Format de date invalide', response.data['error'])

    def test_slots_endpoint_invalid_massage(self):
        """Test: Endpoint slots avec massage invalide → HTTP 400."""
        future_date = (timezone.now() + timedelta(days=2)).strftime('%Y-%m-%d')
        
        response = self.client.get(
            f'/api/reservations/slots/?date={future_date}&massage_id=999'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Massage non trouvé ou inactif', response.data['error'])

    def test_phone_validation(self):
        """Test: Validation du format du numéro de téléphone."""
        # Test avec des caractères invalides
        invalid_data = self.valid_reservation_data.copy()
        invalid_data['phone'] = 'abc123'
        
        response = self.client.post('/api/reservations/', invalid_data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Le numéro de téléphone ne peut contenir que des chiffres', 
                     response.data['phone'][0])

    def test_email_validation(self):
        """Test: Validation du format de l'email."""
        # Test avec un email invalide
        invalid_data = self.valid_reservation_data.copy()
        invalid_data['email'] = 'email-invalide'
        
        response = self.client.post('/api/reservations/', invalid_data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Veuillez fournir une adresse email valide', 
                     response.data['email'][0])

    def test_xss_prevention(self):
        """Test: Prévention XSS dans les champs texte."""
        # Test avec du code HTML dans le message
        xss_data = self.valid_reservation_data.copy()
        xss_data['message'] = '<script>alert("XSS")</script>Message normal'
        
        response = self.client.post('/api/reservations/', xss_data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Vérifier que le HTML a été échappé
        reservation = Reservation.objects.first()
        self.assertNotEqual(reservation.message, xss_data['message'])
        self.assertIn('&lt;script&gt;', reservation.message)
