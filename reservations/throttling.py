from rest_framework.throttling import AnonRateThrottle


class ReservationThrottle(AnonRateThrottle):
    """
    Throttle personnalisé pour limiter les réservations.
    Limite à 5 réservations par heure par IP pour éviter le spam.
    """
    scope = 'reservation'
    rate = '5/hour'
