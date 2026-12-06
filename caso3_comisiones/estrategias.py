"""Caso 3 - Polimorfismo, patrón Strategy y principio Abierto/Cerrado (OCP)."""
from abc import ABC, abstractmethod
from decimal import Decimal


class EstrategiaComision(ABC):
    """Contrato común: toda estrategia sabe calcular una comisión."""
    descripcion = ""

    @abstractmethod
    def calcular_comision(self, monto_base: Decimal) -> Decimal:
        pass


class ComisionElectronica(EstrategiaComision):
    descripcion = "Tasa fija del 5%"

    def calcular_comision(self, monto_base: Decimal) -> Decimal:
        return monto_base * Decimal('0.05')


class ComisionModa(EstrategiaComision):
    descripcion = "8% si el monto supera $200.000; 4% en caso contrario"

    def calcular_comision(self, monto_base: Decimal) -> Decimal:
        if monto_base > Decimal('200000'):
            return monto_base * Decimal('0.08')
        return monto_base * Decimal('0.04')


class ComisionAlimentos(EstrategiaComision):
    descripcion = "Tasa subsidiada del 1%"

    def calcular_comision(self, monto_base: Decimal) -> Decimal:
        return monto_base * Decimal('0.01')


class ProcesadorLiquidacion:
    """Contexto: recibe la estrategia por inyección de dependencias."""

    def __init__(self, estrategia: EstrategiaComision):
        self.estrategia = estrategia

    def ejecutar_calculo(self, monto: Decimal) -> Decimal:
        return self.estrategia.calcular_comision(monto)


class FabricaEstrategiasComision:
    """Resuelve la estrategia según la categoría. Para una categoría nueva
    solo se crea la clase y se agrega UNA línea al registro (OCP)."""

    _REGISTRO = {
        'ELECTRONICA': ComisionElectronica,
        'MODA': ComisionModa,
        'ALIMENTOS': ComisionAlimentos,
    }

    @staticmethod
    def obtener_estrategia(categoria: str) -> EstrategiaComision:
        registro = FabricaEstrategiasComision._REGISTRO
        if categoria not in registro:
            raise ValueError(f"Categoría '{categoria}' no soportada.")
        return registro[categoria]()

    @staticmethod
    def categorias_soportadas() -> list[str]:
        return list(FabricaEstrategiasComision._REGISTRO)
