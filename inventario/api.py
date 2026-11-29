"""api rest (drf) de inventario: crud de insumos y productos."""
from rest_framework import viewsets

from .models import Insumo, Producto
from .serializers import InsumoSerializer, ProductoSerializer


class InsumoViewSet(viewsets.ModelViewSet):
    """crud completo de insumos (get, post, put, patch, delete)."""
    queryset = Insumo.objects.all()
    serializer_class = InsumoSerializer
    filterset_fields = ['unidad']


class ProductoViewSet(viewsets.ModelViewSet):
    """crud completo de productos con su receta (bom)."""
    queryset = Producto.objects.all()
    serializer_class = ProductoSerializer
    filterset_fields = ['activo']
