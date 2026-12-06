from decimal import Decimal

from django.test import SimpleTestCase
from rest_framework.test import APITestCase

from .estrategias import (ComisionAlimentos, ComisionElectronica, ComisionModa,
                          EstrategiaComision, FabricaEstrategiasComision,
                          ProcesadorLiquidacion)

URL = '/api/caso3/liquidaciones/'


class LiquidacionAPITests(APITestCase):
    def liquidar(self, categoria, monto):
        return self.client.post(URL, {'categoria': categoria, 'monto': str(monto)})

    def test_indice_lista_solo_el_caso_disponible(self):
        r = self.client.get('/api/')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(list(r.data), ['caso3_comisiones'])

    def test_electronica_5_por_ciento(self):
        r = self.liquidar('ELECTRONICA', 1000000)
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(Decimal(r.data['comision']), Decimal('50000.00'))
        self.assertEqual(Decimal(r.data['monto_neto_vendedor']), Decimal('950000.00'))
        self.assertEqual(r.data['estrategia'], 'ComisionElectronica')

    def test_moda_8_por_ciento_sobre_el_umbral(self):
        self.assertEqual(Decimal(self.liquidar('MODA', 250000).data['comision']), Decimal('20000.00'))

    def test_moda_4_por_ciento_en_el_umbral_o_debajo(self):
        self.assertEqual(Decimal(self.liquidar('MODA', 200000).data['comision']), Decimal('8000.00'))
        self.assertEqual(Decimal(self.liquidar('MODA', 100000).data['comision']), Decimal('4000.00'))

    def test_alimentos_1_por_ciento(self):
        self.assertEqual(Decimal(self.liquidar('ALIMENTOS', 80000).data['comision']), Decimal('800.00'))

    def test_categoria_en_minuscula_se_normaliza(self):
        r = self.liquidar('moda', 250000)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['categoria'], 'MODA')

    def test_categoria_no_soportada_devuelve_400(self):
        r = self.liquidar('LICORES', 100000)
        self.assertEqual(r.status_code, 400)
        self.assertIn('categoria', r.data)

    def test_montos_invalidos_devuelven_400(self):
        for monto in ('-5', '0', 'abc'):
            self.assertEqual(self.liquidar('MODA', monto).status_code, 400, monto)

    def test_faltan_campos(self):
        self.assertEqual(self.client.post(URL, {}).status_code, 400)

    def test_redondeo_a_centavos(self):
        r = self.liquidar('ALIMENTOS', '333.33')   # 3.3333 -> 3.33
        self.assertEqual(Decimal(r.data['comision']), Decimal('3.33'))

    def test_listado_de_categorias(self):
        r = self.client.get('/api/caso3/categorias/')
        self.assertEqual([c['categoria'] for c in r.data], ['ELECTRONICA', 'MODA', 'ALIMENTOS'])


class PolimorfismoTests(SimpleTestCase):
    def test_clase_abstracta_no_se_instancia(self):
        with self.assertRaises(TypeError):
            EstrategiaComision()

    def test_mismo_procesador_distintas_estrategias(self):
        monto = Decimal('250000')
        resultados = {type(e).__name__: ProcesadorLiquidacion(e).ejecutar_calculo(monto)
                      for e in (ComisionElectronica(), ComisionModa(), ComisionAlimentos())}
        self.assertEqual(resultados['ComisionElectronica'], Decimal('12500'))
        self.assertEqual(resultados['ComisionModa'], Decimal('20000'))
        self.assertEqual(resultados['ComisionAlimentos'], Decimal('2500'))

    def test_ocp_nueva_categoria_sin_modificar_el_procesador(self):
        class ComisionLicores(EstrategiaComision):
            def calcular_comision(self, monto_base):
                return monto_base * Decimal('0.15')

        self.assertEqual(ProcesadorLiquidacion(ComisionLicores()).ejecutar_calculo(Decimal('1000')), Decimal('150'))

    def test_fabrica_error_en_categoria_desconocida(self):
        with self.assertRaises(ValueError):
            FabricaEstrategiasComision.obtener_estrategia('X')
