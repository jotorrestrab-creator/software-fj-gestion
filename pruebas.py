"""Pruebas funcionales y de manejo de excepciones de Software FJ."""
from decimal import Decimal
from pathlib import Path

from clientes import Cliente, GestorClientes
from servicios import (
    CatalogoServicios, ServicioSala, ServicioEquipo, ServicioAsesoria
)
from reservas import GestorReservas, EstadoReserva
from excepciones import (
    DatosInvalidosError, ReservaInvalidaError, TransicionEstadoError,
    ServicioNoDisponibleError
)
from logger_config import LOGGER


def ejecutar_pruebas():
    """Ejecuta casos positivos y negativos y exige el tipo de error previsto."""
    clientes = GestorClientes()
    catalogo = CatalogoServicios()
    reservas = GestorReservas()
    correctos = fallidos = 0

    def ejecutar(numero, titulo, accion, excepcion_esperada=None):
        """Aísla cada caso y comprueba el tipo exacto de excepción esperado."""
        nonlocal correctos, fallidos
        try:
            resultado = accion()
        except Exception as exc:
            if excepcion_esperada is not None and type(exc) is excepcion_esperada:
                correctos += 1
                print(f"[{numero:02}] OK: {titulo} -> {type(exc).__name__}: {exc}")
                LOGGER.info("Caso %s: excepción específica esperada (%s): %s",
                            numero, type(exc).__name__, titulo)
            else:
                fallidos += 1
                esperado = (excepcion_esperada.__name__
                            if excepcion_esperada is not None else "ninguna excepción")
                print(f"[{numero:02}] FALLÓ: {titulo} -> se esperaba {esperado}; "
                      f"se obtuvo {type(exc).__name__}: {exc}")
                LOGGER.exception("Caso %s fallido: %s", numero, titulo)
        else:
            if excepcion_esperada is not None:
                fallidos += 1
                print(f"[{numero:02}] FALLÓ: {titulo}; se esperaba "
                      f"{excepcion_esperada.__name__}.")
                LOGGER.error("Caso %s: no se produjo %s: %s",
                             numero, excepcion_esperada.__name__, titulo)
            else:
                correctos += 1
                detalle = resultado.resumen() if hasattr(resultado, "resumen") else str(resultado)
                print(f"[{numero:02}] OK: {titulo} -> {detalle}")
                LOGGER.info("Caso %s correcto: %s", numero, titulo)

    # Datos de prueba iniciales.
    cliente = Cliente("Ana Torres", "ana@example.com", "3001234567")
    sala = ServicioSala("Sala Ejecutiva", 80000, 12)
    equipo = ServicioEquipo("Video beam", 45000, 5)
    asesoria = ServicioAsesoria("Asesoría Python", 100000, "Desarrollo de software")

    ejecutar(1, "Registrar cliente válido", lambda: clientes.registrar(cliente))
    ejecutar(2, "Rechazar correo inválido",
             lambda: Cliente("Luis Pérez", "correo", "3001234568"), DatosInvalidosError)
    ejecutar(3, "Rechazar cliente duplicado",
             lambda: clientes.registrar(Cliente("Ana Otra", "ana@example.com", "3001234569")),
             DatosInvalidosError)
    ejecutar(4, "Agregar servicio de sala", lambda: catalogo.agregar(sala))
    ejecutar(5, "Agregar servicio de equipo", lambda: catalogo.agregar(equipo))
    ejecutar(6, "Agregar servicio de asesoría", lambda: catalogo.agregar(asesoria))
    ejecutar(7, "Rechazar sala con capacidad cero",
             lambda: ServicioSala("Sala errónea", 40000, 0), DatosInvalidosError)

    def comprobar_calculo_impuesto_descuento():
        total = sala.calcular_costo(2, impuesto=0.19, descuento=0.10)
        esperado = Decimal("171360.00")
        assert total == esperado, f"Se esperaba {esperado}; se obtuvo {total}."
        return f"Total verificado: ${total}"

    ejecutar(8, "Verificar cálculo con impuesto y descuento",
             comprobar_calculo_impuesto_descuento)
    ejecutar(9, "Crear reserva válida", lambda: reservas.crear(cliente, sala, 2))
    reserva = reservas.reservas[-1]
    ejecutar(10, "Confirmar reserva", lambda: reserva.confirmar())

    def comprobar_procesamiento_y_total():
        total = reserva.procesar()
        assert total == Decimal("160000.00"), f"Importe procesado inesperado: {total}."
        assert total == reserva.total, "El procesamiento y el resumen muestran importes distintos."
        assert reserva.estado is EstadoReserva.CONFIRMADA
        return f"Total procesado y mostrado: ${total}"

    ejecutar(11, "Procesar reserva confirmada y verificar importe",
             comprobar_procesamiento_y_total)

    equipo.cambiar_disponibilidad(False)
    ejecutar(12, "Rechazar reserva de servicio no disponible",
             lambda: reservas.crear(cliente, equipo, 1), ServicioNoDisponibleError)
    ejecutar(13, "Rechazar duración cero",
             lambda: reservas.crear(cliente, asesoria, 0), DatosInvalidosError)
    ejecutar(14, "Cancelar reserva confirmada",
             lambda: reserva.cancelar("Solicitud del cliente"))
    ejecutar(15, "Rechazar procesamiento de reserva cancelada",
             lambda: reserva.procesar(), ReservaInvalidaError)

    ejecutar(16, "Rechazar tasa de impuesto negativa",
             lambda: sala.calcular_costo(1, impuesto=-0.01), DatosInvalidosError)
    ejecutar(17, "Rechazar descuento superior al 100 por ciento",
             lambda: sala.calcular_costo(1, descuento=1.01), DatosInvalidosError)
    ejecutar(18, "Rechazar objeto que no es un servicio",
             lambda: catalogo.agregar("servicio incorrecto"), DatosInvalidosError)
    ejecutar(19, "Rechazar confirmación de reserva cancelada",
             lambda: reserva.confirmar(), TransicionEstadoError)
    ejecutar(20, "Rechazar segunda cancelación",
             lambda: reserva.cancelar("Segundo intento"), TransicionEstadoError)
    ejecutar(21, "Rechazar cantidad de equipos superior al inventario libre",
             lambda: ServicioEquipo("Equipo temporal", 10000, 2).calcular_costo(3),
             ServicioNoDisponibleError)
    ejecutar(22, "Rechazar duración no numérica",
             lambda: reservas.crear(cliente, sala, "dos horas"), DatosInvalidosError)
    ejecutar(23, "Informar búsqueda de servicio inexistente",
             lambda: catalogo.buscar("id-inexistente"), LookupError)
    ejecutar(24, "Rechazar creación de reserva con cliente inválido",
             lambda: reservas.crear("no es cliente", sala, 1), DatosInvalidosError)
    ejecutar(25, "Rechazar cantidad fraccionaria de equipos",
             lambda: equipo.calcular_costo(1.5), DatosInvalidosError)
    ejecutar(26, "Rechazar cantidad de equipos no numérica",
             lambda: equipo.calcular_costo("varios"), DatosInvalidosError)

    def comprobar_encadenamiento():
        """Provoca una falla al recuperar el precio y verifica su causa original."""
        reserva_prueba = reservas.crear(cliente, sala, 1)
        reserva_prueba.confirmar()

        def obtener_total_con_fallo():
            raise DatosInvalidosError("Fallo interno simulado al validar el precio confirmado.")

        reserva_prueba._obtener_total_confirmado = obtener_total_con_fallo
        try:
            reserva_prueba.procesar()
        except ReservaInvalidaError as exc:
            if type(exc.__cause__) is not DatosInvalidosError:
                raise AssertionError("No se conservó DatosInvalidosError como causa.")
            return f"Causa original conservada: {type(exc.__cause__).__name__}"
        raise AssertionError("Se esperaba ReservaInvalidaError.")

    ejecutar(27, "Verificar encadenamiento de excepciones", comprobar_encadenamiento)

    def comprobar_registro_error():
        """Genera un error único y verifica su escritura efectiva en el archivo."""
        identificador = "PRUEBA_LOG_FASE4_2026"
        try:
            raise DatosInvalidosError(identificador)
        except DatosInvalidosError:
            pass
        archivo_log = Path(__file__).resolve().parent / "logs" / "sistema.log"
        contenido_log = archivo_log.read_text(encoding="utf-8")
        if identificador not in contenido_log:
            raise AssertionError("El error no aparece en logs/sistema.log.")
        return f"Error registrado en {archivo_log.relative_to(Path(__file__).resolve().parent)}"

    ejecutar(28, "Verificar escritura efectiva de errores en el log", comprobar_registro_error)

    def comprobar_inventario_acumulado():
        """Dos reservas pendientes no sobre venden; la segunda falla al confirmar."""
        servicio = ServicioEquipo("Cámara para prueba acumulada", 50000, 5)
        primera = reservas.crear(cliente, servicio, 4)
        segunda = reservas.crear(cliente, servicio, 4)
        primera.confirmar()
        assert servicio.unidades_totales == 5
        assert servicio.unidades_comprometidas == 4
        assert servicio.unidades_disponibles == 1
        try:
            segunda.confirmar()
        except ServicioNoDisponibleError:
            assert segunda.estado is EstadoReserva.PENDIENTE
            assert servicio.unidades_comprometidas == 4
            assert servicio.unidades_disponibles == 1
            return "4 unidades comprometidas; segunda reserva rechazada; 1 libre"
        raise AssertionError("Se permitió confirmar dos reservas de 4 con solo 5 unidades.")

    ejecutar(29, "Evitar sobreventa por reservas acumuladas", comprobar_inventario_acumulado)

    def comprobar_liberacion_inventario():
        """Cancelar una reserva confirmada libera sus unidades para otra reserva."""
        servicio = ServicioEquipo("Proyector para liberación", 35000, 5)
        primera = reservas.crear(cliente, servicio, 4)
        primera.confirmar()
        assert servicio.unidades_disponibles == 1
        primera.cancelar("Prueba de liberación")
        assert servicio.unidades_comprometidas == 0
        assert servicio.unidades_disponibles == 5
        segunda = reservas.crear(cliente, servicio, 5)
        segunda.confirmar()
        assert servicio.unidades_comprometidas == 5
        assert servicio.unidades_disponibles == 0
        return "Cancelación liberó 4; nueva reserva comprometió 5 unidades"

    ejecutar(30, "Liberar inventario al cancelar y permitir nueva reserva",
             comprobar_liberacion_inventario)

    def comprobar_servicio_desactivado_al_confirmar():
        """Una reserva pendiente no se confirma si el servicio fue desactivado."""
        servicio = ServicioSala("Sala desactivada para prueba", 60000, 8)
        pendiente = reservas.crear(cliente, servicio, 1)
        servicio.cambiar_disponibilidad(False)
        try:
            pendiente.confirmar()
        except ServicioNoDisponibleError:
            assert pendiente.estado is EstadoReserva.PENDIENTE
            assert pendiente.total == Decimal("60000.00")
            return "Servicio inactivo: reserva permanece pendiente y no se confirma"
        raise AssertionError("Se confirmó una reserva cuyo servicio estaba desactivado.")

    ejecutar(31, "Revalidar disponibilidad del servicio al confirmar",
             comprobar_servicio_desactivado_al_confirmar)

    def comprobar_precio_confirmado_inmutable():
        """Un cambio posterior de tarifa no modifica el importe confirmado."""
        servicio = ServicioSala("Sala con tarifa variable", 20000, 10)
        nueva_reserva = reservas.crear(cliente, servicio, 1)
        nueva_reserva.confirmar()
        precio_acordado = nueva_reserva.total
        servicio.tarifa_base = Decimal("60000")
        total_procesado = nueva_reserva.procesar()
        assert precio_acordado == Decimal("20000.00")
        assert total_procesado == precio_acordado
        assert nueva_reserva.total == precio_acordado
        assert "$20000.00" in nueva_reserva.resumen()
        return "Precio confirmado y procesado permanece en $20000.00"

    ejecutar(32, "Conservar precio confirmado ante cambios posteriores de tarifa",
             comprobar_precio_confirmado_inmutable)

    ejecutar(33, "Rechazar procesamiento de reserva pendiente",
             lambda: reservas.crear(cliente, sala, 1).procesar(), TransicionEstadoError)

    def comprobar_impuesto_dos_equipos():
        servicio = ServicioEquipo("Dos equipos con impuesto", 35000, 4)
        total = servicio.calcular_costo(2, impuesto=0.19)
        esperado = Decimal("83300.00")
        assert total == esperado, f"Se esperaba {esperado}; se obtuvo {total}."
        return f"Dos equipos con impuesto: ${total}"

    ejecutar(34, "Verificar cálculo de dos equipos con impuesto", comprobar_impuesto_dos_equipos)

    total = correctos + fallidos
    print(f"\nResumen: {correctos} correctas; {fallidos} fallidas; total {total}.")
    LOGGER.info("Resumen de pruebas: %s correctas, %s fallidas", correctos, fallidos)
    return correctos, fallidos


if __name__ == "__main__":
    ejecutar_pruebas()
