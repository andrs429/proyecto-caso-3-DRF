# Caso 3 — Comisiones con Python y DRF

> **Documentación:** diagrama de clases UML y manual de usuario en la carpeta [`proyecto/`](../proyecto/README.md).

Esta copia de trabajo contiene únicamente la aplicación `caso3_comisiones`. Las secciones de los demás casos se conservan como referencia de la versión completa, pero sus aplicaciones no están presentes ni sus APIs activas en este directorio.

## Puesta en marcha

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt

python manage.py migrate
python manage.py runserver
```

Abra <http://127.0.0.1:8000/api/> (API navegable de DRF: permite probar cada endpoint desde el navegador).

La portada <http://127.0.0.1:8000/api/> muestra el enlace al Caso 3.

## Pruebas automáticas

```bash
python manage.py test caso3_comisiones
```

## Mapa de casos

| Caso | App | Pilar POO | Endpoints (prefijo `/api/casoN/`) |
|---|---|---|---|
| 1 | `caso1_envios` | Encapsulamiento + Patrón Estado | `GET/POST envios/` · `GET/PATCH envios/{id}/` |
| 2 | `caso2_activos` | Herencia múltiple, Mixins, Managers | `equipos/` · `licencias/` (CRUD) · `…/eliminados/` |
| 3 | `caso3_comisiones` | Polimorfismo + Strategy + OCP | `POST liquidaciones/` · `GET categorias/` |
| 4 | `caso4_urgencias` | Composición + transacciones atómicas | `POST/GET admisiones/` · `GET admisiones/{id}/` |
| 5 | `caso5_banco` | Jerarquía de excepciones + handler global | `POST transferencias/` · `cuentas/` · `historial/` |
| 6 | `caso6_biblioteca` | Herencia (proxy), polimorfismo, encapsulamiento | `materiales/` · `POST prestamos/` · `POST devoluciones/` · `historial/` · `GET resumen/` |

Ejemplos listos para ejecutar en `ejemplos.http` (extensión *REST Client* de VS Code) o con `curl`.

---

## Caso 1 — Envíos (máquina de estados)

`CREADO → BODEGA → RUTA → ENTREGADO`, y `CANCELADO` desde CREADO o BODEGA. Los estados finales no admiten cambios.

```bash
curl -X POST   localhost:8000/api/caso1/envios/       -H "Content-Type: application/json" -d '{"codigo_seguimiento":"ENV-1"}'
curl -X PATCH  localhost:8000/api/caso1/envios/1/     -H "Content-Type: application/json" -d '{"estado":"ENTREGADO"}'        # ignorado (read_only)
curl -X PATCH  localhost:8000/api/caso1/envios/1/     -H "Content-Type: application/json" -d '{"nuevo_estado":"ENTREGADO"}'  # 400: salto inválido
curl -X PATCH  localhost:8000/api/caso1/envios/1/     -H "Content-Type: application/json" -d '{"nuevo_estado":"BODEGA"}'     # 200
```

- `estado` es solo lectura; el cambio se pide con `nuevo_estado` y lo decide el **modelo** (`transicionar_a`).
- La excepción de dominio (`ValidationError` de Django) se traduce a **400** en el serializador.
  *(Sin esa traducción, DRF respondería 500: no maneja `django.core.exceptions.ValidationError`.)*

## Caso 2 — Activos (Mixins y borrado lógico)

`TimeStampedModel` + `SoftDeleteMixin` → `ActivoBase` → `EquipoFisico` / `LicenciaDigital`.

- `DELETE /api/caso2/equipos/{id}/` → 204, pero la fila **sigue en la BD** (`eliminado=True`).
- Listados y detalle usan `objects` (SoftDeleteManager): lo eliminado no aparece (404).
- `GET …/eliminados/` usa `all_objects` (auditoría).
- El `codigo_inventario` de un activo eliminado **no puede reutilizarse** (la restricción UNIQUE sigue vigente); la API responde 400.

## Caso 3 — Comisiones (Strategy)

```bash
curl -X POST localhost:8000/api/caso3/liquidaciones/ -H "Content-Type: application/json" -d '{"categoria":"MODA","monto":"250000"}'
```

Electrónica 5 % · Moda 8 % si supera $200.000 (4 % en otro caso) · Alimentos 1 %.
La vista no tiene `if/elif` por categoría: `FabricaEstrategiasComision` elige la estrategia y `ProcesadorLiquidacion` la ejecuta.

**Agregar una categoría (OCP):** crear `ComisionLicores(EstrategiaComision)` y añadir `'LICORES': ComisionLicores` a `_REGISTRO`. `ProcesadorLiquidacion` y la vista no cambian.

## Caso 4 — Urgencias (composición + atomicidad)

```bash
curl -X POST localhost:8000/api/caso4/admisiones/ -H "Content-Type: application/json" -d '{
  "paciente_documento":"1017123456", "motivo_consulta":"Dolor torácico",
  "triaje":{"nivel_gravedad":4,"descripcion_sintomas":"Dolor opresivo"},
  "signos_vitales":[{"tipo":"temperatura","valor":"37.8"},{"tipo":"saturacion","valor":"93.5"}]}'
```

- Un solo POST crea `Admision` + `Triaje` (1:1) + `SignoVital` (1:N) dentro de `@transaction.atomic`.
- Cualquier falla (validación o persistencia) revierte **todo**; las pruebas lo verifican simulando errores de BD.
- **Convención de gravedad:** `nivel_gravedad` 5 = máxima gravedad; `calcular_prioridad() = 6 - nivel` (1 = atender primero). `GET admisiones/` devuelve la cola ordenada por gravedad.

## Caso 5 — Core bancario (excepciones de dominio)

```
APIException ◁── CoreBancarioException (400) ◁── FondosInsuficientesException (422)
                                             ◁── AlertaFraudeException (403)
```

```bash
curl -X POST localhost:8000/api/caso5/cuentas/ -H "Content-Type: application/json" -d '{"numero":"111","titular":"Ana","saldo":"50000"}'
curl -X POST localhost:8000/api/caso5/cuentas/ -H "Content-Type: application/json" -d '{"numero":"222","titular":"Beto","saldo":"0"}'
curl -X POST localhost:8000/api/caso5/transferencias/ -H "Content-Type: application/json" -d '{"cuenta_origen":"111","cuenta_destino":"222","monto":"10000"}'
```

| Situación | HTTP | `code` |
|---|---|---|
| Cuenta con alerta de fraude, o `"sospechosa": true` | 403 | `alerta_fraude_activa` |
| Monto mayor al saldo | 422 | `fondos_insuficientes` |
| Monto > $5.000.000, misma cuenta, cuenta inexistente | 400 | `error_core_bancario` |
| Monto inválido (≤ 0, texto) | 400 | (validación estándar de DRF) |

La vista (`TransferenciaBancariaAPIView`) **no tiene `try/except`**: el servicio lanza (`raise`) la excepción y el manejador global (`handlers.py`) la traduce a JSON añadiendo `code`.
Orden de reglas: antifraude → límite operativo → fondos.

---

## Caso 6 — Biblioteca (herencia y polimorfismo sobre BD)

`Material` (tabla única) con modelos *proxy* `Libro`, `Revista` y `Dvd`: cada uno redefine `calcular_multa()` y `DIAS_PRESTAMO`.

```bash
curl -X POST localhost:8000/api/caso6/materiales/ -H "Content-Type: application/json" -d '{"codigo":"lib-001","titulo":"Rayuela","tipo":"LIBRO","ejemplares":2,"autor":"Cortázar"}'
curl -X POST localhost:8000/api/caso6/prestamos/ -H "Content-Type: application/json" -d '{"documento":"1001","codigo":"LIB-001","fecha":"2026-11-02"}'
curl -X POST localhost:8000/api/caso6/devoluciones/ -H "Content-Type: application/json" -d '{"documento":"1001","codigo":"LIB-001","fecha":"2026-11-26"}'   # multa 10000
```

| Error del ejercicio puro | Respuesta HTTP |
|---|---|
| `KeyError` (material o préstamo inexistente) | 404 |
| `ValueError` (duplicado, límite de 3, fecha anterior, código inválido) | 400 |
| `RuntimeError` (sin ejemplares) | 409 |

---

## Estructura

```
casos_drf/
├── config/                 settings.py, urls.py, wsgi.py
├── caso1_envios/           models · serializers · views · urls · tests
├── caso2_activos/
├── caso3_comisiones/       estrategias.py (ABC + Strategy + Factory)
├── caso4_urgencias/
├── caso5_banco/            exceptions.py · handlers.py · servicios.py
├── caso6_biblioteca/       models.py (proxy) · servicios.py · exceptions.py
├── ejemplos.http
└── manage.py
```

## Notas

- Configuración de **aula**: SQLite, `DEBUG=True`, sin autenticación. No usar así en producción.
- Los diagramas de flujo y las explicaciones línea por línea están en los PDF de cada caso.
