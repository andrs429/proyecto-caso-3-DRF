from django.urls import path

from .views import CategoriasAPIView, LiquidacionAPIView

urlpatterns = [
    path('liquidaciones/', LiquidacionAPIView.as_view(), name='liquidacion'),
    path('categorias/', CategoriasAPIView.as_view(), name='categorias'),
]
