from decimal import ROUND_HALF_UP, Decimal

from rest_framework.response import Response
from rest_framework.views import APIView

from .estrategias import FabricaEstrategiasComision, ProcesadorLiquidacion
from .serializers import LiquidacionEntradaSerializer

CENTAVOS = Decimal('0.01')


class LiquidacionAPIView(APIView):
    """POST /liquidaciones/ {"categoria": "MODA", "monto": "250000"}

    La vista no contiene ningún if/elif por categoría: la fábrica elige la
    estrategia y el procesador la ejecuta (polimorfismo).
    """

    def post(self, request):
        entrada = LiquidacionEntradaSerializer(data=request.data)
        entrada.is_valid(raise_exception=True)
        categoria = entrada.validated_data['categoria']
        monto = entrada.validated_data['monto']

        estrategia = FabricaEstrategiasComision.obtener_estrategia(categoria)
        procesador = ProcesadorLiquidacion(estrategia)
        comision = procesador.ejecutar_calculo(monto).quantize(CENTAVOS, rounding=ROUND_HALF_UP)

        return Response({
            'categoria': categoria,
            'estrategia': type(estrategia).__name__,
            # Texto con 2 decimales: el dinero no debe viajar como float
            'monto_base': f"{monto:.2f}",
            'comision': f"{comision:.2f}",
            'monto_neto_vendedor': f"{monto - comision:.2f}",
        })


class CategoriasAPIView(APIView):
    """GET /categorias/ lista las categorías soportadas y su regla de comisión."""

    def get(self, request):
        return Response([
            {'categoria': c, 'regla': FabricaEstrategiasComision.obtener_estrategia(c).descripcion}
            for c in FabricaEstrategiasComision.categorias_soportadas()
        ])
