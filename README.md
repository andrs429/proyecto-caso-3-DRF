# Caso 3 - Motor de comisiones para marketplace

Proyecto del SENA hecho con Python y Django Rest Framework.

Es una API que calcula cuánta comisión se queda la plataforma por cada venta. La comisión depende de la categoría del producto:

- Electrónica: 5% del valor de la venta.
- Moda: 8% si la venta pasa de $200.000, y 4% si es igual o menor.
- Alimentos: 1%.

Para no llenar el código de if/elif, cada categoría tiene su propia clase con su forma de calcular (patrón Strategy). Una fábrica escoge la clase según la categoría y el procesador la usa. Así, si mañana hay una categoría nueva, solo se crea una clase más y se registra en la fábrica, sin tocar el resto.

## Carpetas

- caso 3 drf: el proyecto (manage.py, config y la app caso3_comisiones).
- proyecto: la documentación (manual de usuario, diagrama de clases, explicación de la solución en Word y el enunciado).

## Cómo correrlo

Desde la carpeta "caso 3 drf":

```
cd "caso 3 drf"
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Después se abre en el navegador:

- http://127.0.0.1:8000/api/caso3/categorias/
- http://127.0.0.1:8000/api/caso3/liquidaciones/

Para correr las pruebas:

```
python manage.py test caso3_comisiones
```

## Más información

En la carpeta proyecto están:

- MANUAL_USUARIO_CASO3.md: el manual de usuario.
- EXPLICACION_SOLUCION.docx: la explicación de la solución (polimorfismo y principio abierto/cerrado), dividida en tres partes, una por estudiante.
- diagrama_clases_caso3.png: el diagrama de clases.
