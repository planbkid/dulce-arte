"""api rest (drf) de despacho: crud de despachos."""
from rest_framework import viewsets

from .models import Despacho
from .serializers import DespachoSerializer


class DespachoViewSet(viewsets.ModelViewSet):
    """crud completo de despachos (get, post, put, patch, delete)."""
    queryset = Despacho.objects.select_related('pedido', 'repartidor').all()
    serializer_class = DespachoSerializer
    filterset_fields = ['estado']
