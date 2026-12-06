# Caso 3 - Motor de comisiones para marketplace

Proyecto del SENA hecho con Python y Django Rest Framework.

Es una API que calcula cuánta comisión se queda la plataforma por cada venta. La comisión depende de la categoría del producto:

- Electrónica: 5% del valor de la venta.
- Moda: 8% si la venta pasa de $200.000, y 4% si es igual o menor.
- Alimentos: 1%.

Para no llenar el código de if/elif, cada categoría tiene su propia clase con su forma de calcular (patrón Strategy). Una fábrica escoge la clase según la categoría y el procesador la usa. Así, si mañana hay una categoría nueva, solo se crea una clase más y se registra en la fábrica, sin tocar el resto.

## Carpetas

- casos_drf: el proyecto (manage.py, config y la app caso3_comisiones).
- docs: el manual de usuario, el diagrama de clases y el enunciado.

## Cómo correrlo

Desde la carpeta casos_drf:

```
source .venv/bin/activate
python manage.py runserver
```

En Windows se activa con `.venv\Scripts\activate`.

Si no existe la carpeta .venv, primero hay que crearla:

```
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

El manual de usuario está en docs/MANUAL_USUARIO_CASO3.md y el diagrama de clases en docs/diagrama_clases_caso3.png.
