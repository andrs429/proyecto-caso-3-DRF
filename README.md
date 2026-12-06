# Caso 3 — Motor de Comisiones para Marketplace

**SENA · Programación Orientada a Objetos con Python y Django Rest Framework**

API REST que calcula la comisión que retiene un marketplace multi-vendedor sobre cada venta, según la categoría del producto. Aplica el patrón **Strategy** con una **fábrica**, de modo que agregar una categoría nueva no obliga a modificar el código existente (principio **Abierto/Cerrado**).

| Categoría | Comisión |
|---|---|
| `ELECTRONICA` | 5 % fijo |
| `MODA` | 8 % si el monto supera $200.000; 4 % si es igual o inferior |
| `ALIMENTOS` | 1 % |

## Estructura del repositorio

```
caso3-motor-comisiones/
├── README.md                 ← esta portada
├── docs/                     ← documentación
│   ├── MANUAL_USUARIO_CASO3.md
│   ├── diagrama_clases_caso3.png (.svg, .dot)
│   ├── comandos_servidor_caso3.txt
│   └── enunciado_caso3.pdf
└── casos_drf/                ← proyecto Django + DRF
    ├── manage.py
    ├── config/               configuración y rutas raíz
    ├── caso3_comisiones/     estrategias · fábrica · serializers · vistas · pruebas
    └── requirements.txt
```

## Cómo ejecutarlo

```bash
cd casos_drf
python -m venv .venv                 # solo si no existe la carpeta .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt      # solo la primera vez
python manage.py migrate
python manage.py runserver
```

Abrir en el navegador:

- <http://127.0.0.1:8000/api/caso3/categorias/>
- <http://127.0.0.1:8000/api/caso3/liquidaciones/>

Pruebas automáticas:

```bash
python manage.py test caso3_comisiones
```

## Documentación

- [Manual de usuario](docs/MANUAL_USUARIO_CASO3.md)
- [Documentación y diagrama de clases](docs/README.md)

![Diagrama de clases](docs/diagrama_clases_caso3.png)
