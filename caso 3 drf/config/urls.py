"""Rutas raíz: cada caso de estudio vive bajo /api/casoN/."""
from django.urls import include, path
from rest_framework.response import Response
from rest_framework.views import APIView


class IndiceAPIView(APIView):
    """Portada de la API disponible en esta copia del proyecto."""

    def get(self, request):
        return Response({
            "caso3_comisiones": request.build_absolute_uri("/api/caso3/")
        })


urlpatterns = [
    path("api/", IndiceAPIView.as_view(), name="indice"),
    path("api/caso3/", include("caso3_comisiones.urls")),
]
