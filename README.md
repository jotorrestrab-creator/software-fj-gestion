# Software FJ — Gestión de clientes, servicios y reservas

Proyecto académico de Programación (213023), Fase 4 – Prácticas simuladas, UNAD.

Aplicación en Python con programación orientada a objetos y una interfaz gráfica de escritorio desarrollada con Tkinter.

## Requisitos
- Python 3.10 o superior.
- Tkinter (incluido habitualmente en las instalaciones estándar de Python).
- Jupyter Notebook o JupyterLab, únicamente para abrir el archivo `Software_FJ_Fase4.ipynb`.
- No requiere paquetes externos para ejecutar la aplicación ni las pruebas.

## Ejecución
Desde la carpeta raíz del proyecto:

```bash
python -X utf8 interfaz.py
```

Se abrirá la interfaz gráfica con las pestañas Clientes, Servicios y Reservas. También se conserva la demostración por consola:

```bash
python -X utf8 main.py
python -X utf8 pruebas.py
```

La batería automatizada contiene **34 escenarios** positivos y negativos. El cuaderno `Software_FJ_Fase4.ipynb` presenta la ejecución de las pruebas y demostraciones de inventario y precio confirmado.

## Funciones de la interfaz
- **Clientes:** registrar clientes con validación de nombre, correo y teléfono.
- **Servicios:** agregar salas, alquiler de equipos y asesorías con sus parámetros específicos.
- **Reservas:** crear reservas, confirmarlas, procesarlas y cancelarlas.
- **Inventario:** las unidades de equipo se comprometen al confirmar una reserva y se liberan al cancelarla. El sistema impide confirmar reservas que excedan las unidades libres.
- **Precios:** el importe se fija al confirmar la reserva. Los cambios posteriores en la tarifa del servicio no alteran el importe acordado ni el valor procesado.
- **Validaciones:** mostrar errores controlados mediante ventanas emergentes.
- **Registro:** conservar los eventos y errores técnicos en `logs/sistema.log`.

Al iniciar, se cargan diez servicios de demostración: tres espacios (Sala Norte, Sala de reuniones y Auditorio principal), cuatro equipos (Proyector, Computador portátil, Equipo de sonido y Cámara de video) y tres asesorías (Python, empresarial y tecnológica).

## Estructura
- `entidades.py`: clase abstracta base Entidad.
- `clientes.py`: Cliente, validaciones y gestor de clientes.
- `servicios.py`: clase abstracta Servicio, tres especializaciones, control de inventario y catálogo.
- `reservas.py`: reservas, estados, compromiso/liberación de recursos y precio fijado al confirmar.
- `excepciones.py`: excepciones personalizadas.
- `logger_config.py`: configuración del registro de eventos.
- `main.py`: demostración por consola.
- `interfaz.py`: interfaz gráfica de escritorio con Tkinter.
- `pruebas.py`: batería de 34 escenarios con comprobación del tipo específico de excepción esperado.
- `Software_FJ_Fase4.ipynb`: cuaderno reproducible de demostración y pruebas.
- `docs/ESCENARIOS_DE_PRUEBA.md`: matriz de escenarios y resultados esperados.
- `docs/DISENO_TECNICO.md`: descripción de la arquitectura y las reglas de negocio.

## Reglas de funcionamiento y alcance
- Clientes, servicios y reservas se gestionan en objetos y listas durante la ejecución. Al cerrar la aplicación, la información operativa se reinicia; no se usa base de datos ni almacenamiento persistente.
- Las reservas de equipos en estado pendiente no consumen inventario. Al confirmar, se comprometen las unidades solicitadas; si no hay existencias suficientes, la confirmación se rechaza.
- Al cancelar una reserva confirmada, las unidades comprometidas se devuelven al inventario. Una reserva cancelada no puede liberar inventario por segunda vez.
- La disponibilidad del servicio se comprueba tanto al crear como al confirmar una reserva.
- El precio de una reserva se fija al confirmarla. El procesamiento devuelve ese mismo importe, aunque posteriormente cambie la tarifa general del servicio.
- El archivo de log registra eventos técnicos; no es almacenamiento de datos de negocio.
- Los servicios especializados redefinen `calcular_costo` y aplican sus validaciones particulares. El cálculo acepta parámetros opcionales de impuesto y descuento.

## Pruebas
Ejecutar `python pruebas.py`. Los casos negativos solo se consideran satisfactorios cuando se produce exactamente el tipo de excepción previsto. Las pruebas incluyen inventario acumulado, liberación al cancelar, servicio desactivado al confirmar, consistencia del precio y los cálculos monetarios. La salida final reporta el número de escenarios aprobados y fallidos.
