"""serializers drf para despacho."""
from rest_framework import serializers

from .models import Despacho


class DespachoSerializer(serializers.ModelSerializer):
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)
    cliente = serializers.CharField(source='pedido.cliente_nombre', read_only=True)

    class Meta:
        model = Despacho
        fields = [
            'id', 'pedido', 'cliente', 'repartidor', 'direccion',
            'estado', 'estado_display', 'firma', 'fecha_entrega_real',
        ]
