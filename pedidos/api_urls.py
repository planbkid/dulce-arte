"""rutas de la api rest (drf) + autenticacion jwt."""
from django.urls import path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .api import PedidoViewSet
from inventario.api import InsumoViewSet, ProductoViewSet
from despacho.api import DespachoViewSet

# un router registra el crud completo de cada entidad
router = DefaultRouter()
router.register('pedidos', PedidoViewSet, basename='pedido')
router.register('insumos', InsumoViewSet, basename='insumo')
router.register('productos', ProductoViewSet, basename='producto')
router.register('despachos', DespachoViewSet, basename='despacho')

urlpatterns = [
    # obtener par de tokens (access + refresh) con usuario y contraseña
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    # renovar el access token usando el refresh token
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
urlpatterns += router.urls
