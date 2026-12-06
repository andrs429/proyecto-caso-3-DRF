# Manual de usuario - Caso 3: Motor de comisiones

## Para qué sirve

Esta API calcula la comisión que la plataforma se queda por una venta. Uno le manda la categoría del producto y el valor de la venta, y la API responde cuánto es la comisión y cuánto le queda al vendedor.

Las reglas son:

- ELECTRONICA: 5% del valor.
- MODA: 8% si el valor es mayor a 200000, y 4% si es 200000 o menos.
- ALIMENTOS: 1% del valor.

## Qué se necesita

- Python 3.10 o más nuevo.
- Las librerías Django y djangorestframework (están en requirements.txt).

## Cómo ponerlo a funcionar

Se abre una terminal en la carpeta "caso 3 drf" y se escribe:

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

En Windows el segundo comando es `.venv\Scripts\activate`.

Si ya existe la carpeta .venv no hace falta crearla otra vez, solo se activa y se corre el servidor.

Cuando salga el mensaje "Starting development server at http://127.0.0.1:8000/" ya está funcionando. La terminal se deja abierta mientras se usa la API. Para apagarlo se pulsa Ctrl + C.

## Cómo usarlo

### Ver las categorías

Se abre en el navegador http://127.0.0.1:8000/api/caso3/categorias/ y muestra las tres categorías con su regla.

### Calcular una comisión

Se abre http://127.0.0.1:8000/api/caso3/liquidaciones/ y abajo, en el cuadro que dice Content, se escribe algo como:

```
{"categoria": "MODA", "monto": "250000"}
```

Luego se pulsa el botón POST y la API responde:

```
{
    "categoria": "MODA",
    "estrategia": "ComisionModa",
    "monto_base": "250000.00",
    "comision": "20000.00",
    "monto_neto_vendedor": "230000.00"
}
```

Lo que significa cada dato:

- categoria: la categoría que se calculó.
- estrategia: la clase que hizo el cálculo.
- monto_base: el valor de la venta.
- comision: lo que se queda la plataforma.
- monto_neto_vendedor: lo que le queda al vendedor (monto menos comisión).

### Ejemplos para probar

- ELECTRONICA con 1000000: comisión 50000.00
- MODA con 250000: comisión 20000.00
- MODA con 200000: comisión 8000.00 (no pasa de 200000, por eso es 4%)
- MODA con 100000: comisión 4000.00
- ALIMENTOS con 80000: comisión 800.00

### Errores

Si algo está mal la API responde con error 400:

- Si la categoría no existe (por ejemplo LICORES), dice que no está soportada y muestra las que sí.
- Si el monto es negativo, cero o no es un número, avisa que el monto no es válido.
- Si falta la categoría o el monto, avisa cuál campo falta.

## Pruebas automáticas

Con el servidor apagado se escribe:

```
python manage.py test caso3_comisiones
```

Si todo está bien, al final aparece OK.

## Cómo agregar una categoría nueva

Por ejemplo, Licores con 15%. Se hacen dos cosas en el archivo caso3_comisiones/estrategias.py.

Primero se crea la clase:

```
class ComisionLicores(EstrategiaComision):
    descripcion = "Tasa fija del 15%"

    def calcular_comision(self, monto_base: Decimal) -> Decimal:
        return monto_base * Decimal('0.15')
```

Y luego se agrega una línea en el diccionario _REGISTRO de la fábrica:

```
'LICORES': ComisionLicores,
```

No hay que cambiar el procesador ni la vista. La categoría nueva aparece sola en la lista de categorías y ya se puede usar.

## Archivos del proyecto

Todo está en la carpeta caso3_comisiones:

- estrategias.py: la clase abstracta, las clases de cada categoría, la fábrica y el procesador.
- serializers.py: revisa que la categoría y el monto lleguen bien.
- views.py: las dos pantallas de la API (categorías y liquidaciones).
- urls.py: las direcciones.
- tests.py: las pruebas automáticas.

El diagrama de clases está en esta misma carpeta (diagrama_clases_caso3.png) y la explicación de la solución en EXPLICACION_SOLUCION.docx.
