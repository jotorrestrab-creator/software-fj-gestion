# Diseño técnico y correspondencia con los componentes

## Componentes implementados

| Componente | Archivo | Responsabilidad |
|---|---|---|
| Entidad abstracta | `entidades.py` | Identificador único para las entidades del dominio |
| Cliente | `clientes.py` | Datos validados, encapsulación y gestión en memoria |
| Servicio abstracto | `servicios.py` | Tarifa, disponibilidad, cálculo de costos y operaciones de recursos |
| ServicioSala | `servicios.py` | Servicio especializado con capacidad |
| ServicioEquipo | `servicios.py` | Inventario total, unidades comprometidas y unidades libres |
| ServicioAsesoria | `servicios.py` | Servicio especializado por área de conocimiento |
| Reserva | `reservas.py` | Cliente, servicio, duración, cotización, precio confirmado y estado |
| Excepciones | `excepciones.py` | Errores específicos del dominio |
| Registro de eventos | `logger_config.py` | Archivo de eventos y errores |
| Pruebas | `pruebas.py` | 34 escenarios reproducibles con tipos de excepción esperados |
| Interfaz | `interfaz.py` | Gestión gráfica de clientes, servicios y reservas |

## Conceptos de POO

- **Abstracción:** `Entidad` y `Servicio` definen contratos abstractos.
- **Herencia:** `Cliente` y `Servicio` derivan de `Entidad`; los tres tipos de servicio derivan de `Servicio`.
- **Encapsulamiento:** los datos del cliente se exponen mediante propiedades que validan los valores antes de asignarlos. El inventario comprometido se protege mediante propiedades de solo lectura.
- **Polimorfismo:** cada clase concreta implementa `describir` y `validar_parametros` según sus características y especializa el cálculo de costos cuando corresponde.

## Reglas de inventario y ciclo de reserva

Una reserva de equipo se crea en estado pendiente y verifica que la cantidad sea válida. El inventario no se consume en ese estado. Al confirmar, se vuelve a verificar que el servicio esté activo y que las unidades libres sean suficientes; entonces el servicio incrementa las unidades comprometidas. Si una segunda reserva pretende comprometer más equipos que los restantes, la confirmación se rechaza mediante `ServicioNoDisponibleError`. Al cancelar una reserva confirmada, las unidades se liberan y el indicador interno impide una liberación duplicada.

La disponibilidad del servicio se revisa al crear y al confirmar, de modo que una desactivación posterior a la creación no pueda ser ignorada.

## Política de precios

Mientras una reserva está pendiente, `total` presenta una cotización. Al confirmar, el sistema calcula el precio vigente y lo guarda como precio acordado. `procesar()` recupera el importe confirmado sin recalcular la tarifa del catálogo. Así, los cambios de tarifa posteriores no producen diferencias entre el importe procesado y el resumen de la reserva.

## Variantes de cálculo

Python no implementa sobrecarga tradicional por firma como Java. Para ofrecer distintas formas de cálculo, `calcular_costo` utiliza parámetros opcionales y nombrados: cantidad, impuesto y descuento. Esto permite calcular una tarifa básica, varias unidades, aplicar impuesto o descuento y combinar los parámetros.

## Manejo de excepciones

- `try/except`: control de errores durante el registro y la demostración.
- `try/except/else/finally`: el procesamiento registra el resultado correcto y deja constancia del cierre del intento.
- **Encadenamiento:** se utiliza `raise ... from exc` para conservar la causa original cuando falla la validación del importe confirmado.
- Las pruebas negativas verifican el tipo exacto de excepción previsto, no la mera presencia de cualquier excepción.

## Alcance y límites

Los datos de clientes, servicios y reservas permanecen en memoria durante la ejecución. El archivo de logs registra eventos técnicos; no es una base de datos ni un mecanismo de persistencia de los registros funcionales.
