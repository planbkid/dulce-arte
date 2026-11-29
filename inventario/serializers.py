"""serializers drf para inventario."""
from rest_framework import serializers

from .models import Insumo, Producto, ProductoInsumo


class InsumoSerializer(serializers.ModelSerializer):
    bajo_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Insumo
        fields = ['id', 'nombre', 'unidad', 'stock', 'stock_minimo', 'costo_unitario', 'bajo_stock']

    def validate_stock(self, value):
        # validacion: el stock no puede ser negativo
        if value < 0:
            raise serializers.ValidationError('El stock no puede ser negativo.')
        return value


class ProductoInsumoSerializer(serializers.ModelSerializer):
    insumo_nombre = serializers.CharField(source='insumo.nombre', read_only=True)

    class Meta:
        model = ProductoInsumo
        fields = ['id', 'insumo', 'insumo_nombre', 'cantidad']


class ProductoSerializer(serializers.ModelSerializer):
    receta = ProductoInsumoSerializer(many=True, read_only=True)

    class Meta:
        model = Producto
        fields = ['id', 'nombre', 'descripcion', 'precio_base', 'activo', 'receta']
