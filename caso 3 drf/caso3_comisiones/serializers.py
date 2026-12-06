from decimal import Decimal

from rest_framework import serializers

from .estrategias import FabricaEstrategiasComision


class LiquidacionEntradaSerializer(serializers.Serializer):
    categoria = serializers.CharField(max_length=30)
    monto = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=Decimal('0.01'))

    def validate_categoria(self, value):
        categoria = value.strip().upper()
        if categoria not in FabricaEstrategiasComision.categorias_soportadas():
            raise serializers.ValidationError(
                f"Categoría '{value}' no soportada. "
                f"Use una de: {', '.join(FabricaEstrategiasComision.categorias_soportadas())}."
            )
        return categoria
