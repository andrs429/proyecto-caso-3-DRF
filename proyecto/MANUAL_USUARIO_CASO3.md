# Manual de Usuario — Caso 3: Motor de Comisiones para Marketplace

**SENA — Programación Orientada a Objetos con Python y Django Rest Framework**

## 1. ¿Para qué sirve?

Es una API REST que calcula la **comisión que la plataforma retiene** sobre cada venta de un marketplace multi-vendedor. La regla cambia según la categoría del producto:

| Categoría | Regla de comisión |
|---|---|
| `ELECTRONICA` | 5 % fijo sobre el valor de la venta |
| `MODA` | 8 % si el monto **supera** $200.000; 4 % si es igual o inferior |
| `ALIMENTOS` | 1 % (tarifa subsidiada) |

Además de la comisión, la API devuelve cuánto le queda al vendedor (monto neto).

## 2. Requisitos

- Python 3.10 o superior
- Visual Studio Code (opcional) o cualquier terminal
- Dependencias del proyecto: `Django` y `djangorestframework` (están en `requirements.txt`)

## 3. Instalación y ejecución

Abra una terminal dentro de la carpeta `casos_drf/`:

```bash
# 1) Crear y activar el entorno virtual
python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # Linux / Mac

# 2) Instalar dependencias
pip install -r requirements.txt

# 3) Preparar la base de datos
python manage.py migrate

# 4) Iniciar el servidor
python manage.py runserver
```

Si todo salió bien, la terminal mostrará `Starting development server at http://127.0.0.1:8000/`. Deje esa terminal abierta mientras prueba la API.

## 4. Cómo usar la API

La base es `http://127.0.0.1:8000/api/caso3/`

### 4.1 Consultar las categorías disponibles — `GET /categorias/`

Abra en el navegador: <http://127.0.0.1:8000/api/caso3/categorias/>

Respuesta:

```json
[
  {"categoria": "ELECTRONICA", "regla": "Tasa fija del 5%"},
  {"categoria": "MODA", "regla": "8% si el monto supera $200.000; 4% en caso contrario"},
  {"categoria": "ALIMENTOS", "regla": "Tasa subsidiada del 1%"}
]
```

### 4.2 Liquidar una venta — `POST /liquidaciones/`

Se envía un JSON con la `categoria` y el `monto`.

**Desde el navegador:** abra <http://127.0.0.1:8000/api/caso3/liquidaciones/>, pegue el JSON en el recuadro *Content* y pulse **POST**.

**Desde la terminal (curl):**

```bash
curl -X POST http://127.0.0.1:8000/api/caso3/liquidaciones/ \
  -H "Content-Type: application/json" \
  -d '{"categoria":"MODA","monto":"250000"}'
```

**Respuesta (200 OK):**

```json
{
  "categoria": "MODA",
  "estrategia": "ComisionModa",
  "monto_base": "250000.00",
  "comision": "20000.00",
  "monto_neto_vendedor": "230000.00"
}
```

| Campo | Significado |
|---|---|
| `categoria` | Categoría procesada (se normaliza a mayúsculas) |
| `estrategia` | Clase que calculó la comisión |
| `monto_base` | Valor de la venta |
| `comision` | Comisión retenida por la plataforma (2 decimales) |
| `monto_neto_vendedor` | Monto menos comisión |

### 4.3 Ejemplos de prueba

| Entrada | Comisión esperada |
|---|---|
| `ELECTRONICA` – 1.000.000 | 50.000,00 |
| `MODA` – 250.000 | 20.000,00 (8 %) |
| `MODA` – 200.000 | 8.000,00 (4 %, el límite no se supera) |
| `MODA` – 100.000 | 4.000,00 |
| `ALIMENTOS` – 80.000 | 800,00 |

### 4.4 Errores

| Caso | Respuesta |
|---|---|
| Categoría inexistente (ej. `LICORES`) | **400** con mensaje que lista las categorías válidas |
| Monto negativo, cero o texto | **400** indicando el campo inválido |
| Faltan campos | **400** |

## 5. Pruebas automáticas

```bash
python manage.py test caso3_comisiones
```

Deben pasar todas las pruebas (cálculo por categoría, umbral de Moda, redondeo, errores, y que la clase abstracta no se pueda instanciar).

## 6. Cómo agregar una categoría nueva (principio Abierto/Cerrado)

Ejemplo: Licores con 15 %. Solo se **extiende**, no se modifica la lógica existente.

1. En `caso3_comisiones/estrategias.py` cree la clase:

```python
class ComisionLicores(EstrategiaComision):
    descripcion = "Tasa fija del 15%"

    def calcular_comision(self, monto_base: Decimal) -> Decimal:
        return monto_base * Decimal('0.15')
```

2. Regístrela en `_REGISTRO` de la fábrica:

```python
'LICORES': ComisionLicores,
```

No hay que tocar `ProcesadorLiquidacion`, la vista ni el serializador: la categoría nueva aparece sola en `GET /categorias/` y ya se puede liquidar.

## 7. Estructura del código

| Archivo | Rol |
|---|---|
| `estrategias.py` | Clase abstracta `EstrategiaComision`, estrategias concretas, `FabricaEstrategiasComision` y `ProcesadorLiquidacion` (contexto) |
| `serializers.py` | Valida `categoria` y `monto` de entrada |
| `views.py` | Endpoints `LiquidacionAPIView` y `CategoriasAPIView` |
| `urls.py` | Rutas del caso |
| `tests.py` | Pruebas automáticas |

Diagrama de clases: ver `diagrama_clases_caso3.png`.
