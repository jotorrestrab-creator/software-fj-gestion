# Escenarios de prueba — Software FJ

La batería automatizada de `pruebas.py` ejecuta **34 escenarios**. En los casos negativos se comprueba el tipo específico de excepción esperado; una excepción distinta no se acepta como resultado satisfactorio.

| N.º | Operación | Resultado esperado |
|---:|---|---|
| 1 | Registrar cliente válido | Registro correcto |
| 2 | Registrar correo inválido | `DatosInvalidosError` |
| 3 | Registrar correo duplicado | `DatosInvalidosError` |
| 4 | Agregar servicio de sala | Servicio agregado |
| 5 | Agregar servicio de equipo | Servicio agregado |
| 6 | Agregar servicio de asesoría | Servicio agregado |
| 7 | Crear sala con capacidad cero | `DatosInvalidosError` |
| 8 | Calcular costo con impuesto y descuento | Total exacto de $171.360,00 |
| 9 | Crear reserva válida | Reserva pendiente |
| 10 | Confirmar reserva | Estado confirmado |
| 11 | Procesar reserva confirmada | Total procesado igual al total mostrado: $160.000,00 |
| 12 | Reservar servicio no disponible | `ServicioNoDisponibleError` |
| 13 | Crear reserva con duración cero | `DatosInvalidosError` |
| 14 | Cancelar reserva confirmada | Estado cancelado |
| 15 | Procesar reserva cancelada | `ReservaInvalidaError` |
| 16 | Calcular con impuesto negativo | `DatosInvalidosError` |
| 17 | Calcular con descuento superior al 100 % | `DatosInvalidosError` |
| 18 | Agregar un objeto que no sea Servicio | `DatosInvalidosError` |
| 19 | Confirmar una reserva cancelada | `TransicionEstadoError` |
| 20 | Cancelar una reserva dos veces | `TransicionEstadoError` |
| 21 | Solicitar más equipos que el inventario libre | `ServicioNoDisponibleError` |
| 22 | Crear reserva con duración no numérica | `DatosInvalidosError` |
| 23 | Buscar un servicio inexistente | `LookupError` |
| 24 | Crear reserva con cliente de tipo incorrecto | `DatosInvalidosError` |
| 25 | Solicitar cantidad fraccionaria de equipos | `DatosInvalidosError` |
| 26 | Solicitar cantidad de equipos no numérica | `DatosInvalidosError` |
| 27 | Provocar un error al recuperar el precio confirmado | `ReservaInvalidaError` conserva `DatosInvalidosError` como causa |
| 28 | Generar un error identificable | El identificador aparece en `logs/sistema.log` |
| 29 | Confirmar dos reservas de cuatro equipos con inventario de cinco | La primera se confirma; la segunda genera `ServicioNoDisponibleError`; queda una unidad libre |
| 30 | Cancelar una reserva de equipos confirmada | Se liberan las unidades y pueden asignarse a otra reserva |
| 31 | Desactivar un servicio después de crear una reserva pendiente | La confirmación se rechaza y la reserva permanece pendiente |
| 32 | Cambiar la tarifa después de confirmar | El procesamiento y el resumen conservan el precio confirmado de $20.000,00 |
| 33 | Procesar una reserva pendiente | `TransicionEstadoError` |
| 34 | Calcular dos equipos con impuesto del 19 % | Total exacto de $83.300,00 |

## Reglas de inventario comprobadas

Las reservas pendientes no descuentan existencias. Al confirmar una reserva de equipos, el servicio comprueba las unidades libres y compromete la cantidad solicitada. Si el inventario libre no es suficiente, la confirmación se rechaza y la reserva permanece pendiente. Al cancelar una reserva confirmada, sus unidades se liberan una sola vez.

## Política de precios comprobada

La reserva conserva una cotización mientras está pendiente. Al confirmarse, calcula y fija el precio vigente. El método `procesar()` devuelve ese importe confirmado y no recalcula la tarifa general del servicio; por tanto, el valor procesado y el valor presentado en el resumen permanecen iguales.

## Ejecución y evidencia

Desde la carpeta raíz del repositorio, ejecutar:

```bash
python pruebas.py
python main.py
```

La salida esperada de la batería es `34 correctas; 0 fallidas; total 34`. El archivo `logs/sistema.log` conserva eventos y errores técnicos. Los registros de clientes, servicios y reservas permanecen en memoria; el log no es una base de datos ni almacena esos datos de negocio.

El archivo `Software_FJ_Fase4.ipynb` incluye celdas para reproducir la batería y observar los escenarios de inventario y precio fijado.
