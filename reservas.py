"""Gestión de reservas, estados y manejo avanzado de excepciones."""
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from entidades import Entidad
from clientes import Cliente
from servicios import Servicio, decimal_positivo
from excepciones import DatosInvalidosError, ReservaInvalidaError, TransicionEstadoError
from logger_config import LOGGER


class EstadoReserva(str, Enum):
    """Estados permitidos para el ciclo de vida de una reserva."""
    PENDIENTE = "Pendiente"
    CONFIRMADA = "Confirmada"
    CANCELADA = "Cancelada"


class Reserva(Entidad):
    """Relaciona un cliente con servicio, duración, precio y estado."""

    def __init__(self, cliente, servicio, duracion_horas):
        super().__init__()
        if not isinstance(cliente, Cliente):
            raise DatosInvalidosError("Cliente inválido.")
        if not isinstance(servicio, Servicio):
            raise DatosInvalidosError("Servicio inválido.")
        servicio.validar_disponibilidad()
        self.cliente = cliente
        self.servicio = servicio
        self.duracion_horas = decimal_positivo(duracion_horas, "Duración")
        self.estado = EstadoReserva.PENDIENTE
        self.creada_en = datetime.now(timezone.utc)
        # La reserva pendiente muestra una cotización; el precio se fija al confirmar.
        self._total_estimado = servicio.calcular_costo(self.duracion_horas)
        self._total_confirmado = None
        self._recursos_comprometidos = False
        LOGGER.info("Reserva creada: %s", self.id)

    @property
    def total(self):
        """Devuelve el precio confirmado o, si está pendiente, la cotización."""
        return self._total_confirmado if self._total_confirmado is not None else self._total_estimado

    @property
    def recursos_comprometidos(self):
        """Indica si la reserva tiene recursos del servicio asignados."""
        return self._recursos_comprometidos

    def confirmar(self):
        """Revalida el servicio, compromete recursos y fija el precio acordado."""
        if self.estado is not EstadoReserva.PENDIENTE:
            raise TransicionEstadoError("Solo se confirma una reserva pendiente.")

        # La disponibilidad puede haber cambiado desde la creación de la reserva.
        self.servicio.validar_disponibilidad()
        total_confirmado = self.servicio.calcular_costo_reserva(self.duracion_horas)
        self.servicio.comprometer_recursos(self.duracion_horas)

        # Solo después de comprometer recursos se cierra la confirmación.
        self._total_confirmado = total_confirmado
        self._recursos_comprometidos = True
        self.estado = EstadoReserva.CONFIRMADA
        LOGGER.info("Reserva confirmada: %s | total fijado=%s", self.id, self.total)
        return self

    def cancelar(self, motivo="Sin especificar"):
        """Cancela una reserva y libera los recursos que hubiera comprometido."""
        if self.estado is EstadoReserva.CANCELADA:
            raise TransicionEstadoError("La reserva ya está cancelada.")
        if not isinstance(motivo, str) or not motivo.strip():
            raise DatosInvalidosError("Motivo de cancelación obligatorio.")

        if self._recursos_comprometidos:
            self.servicio.liberar_recursos(self.duracion_horas)
            self._recursos_comprometidos = False
        self.estado = EstadoReserva.CANCELADA
        LOGGER.warning("Reserva cancelada: %s | %s", self.id, motivo.strip())
        return self

    def _obtener_total_confirmado(self):
        """Valida y devuelve el importe fijado al confirmar la reserva."""
        if (not isinstance(self._total_confirmado, Decimal)
                or not self._total_confirmado.is_finite()
                or self._total_confirmado <= 0):
            raise DatosInvalidosError("La reserva no tiene un importe confirmado válido.")
        return self._total_confirmado

    def procesar(self):
        """Procesa la reserva usando el precio fijado al confirmarla.

        Los cambios posteriores de tarifa no alteran el valor acordado ni el
        importe mostrado en el resumen.
        """
        if self.estado is EstadoReserva.CANCELADA:
            raise ReservaInvalidaError("No se procesa una reserva cancelada.")
        if self.estado is not EstadoReserva.CONFIRMADA:
            raise TransicionEstadoError("Solo se procesa una reserva confirmada.")
        self.servicio.validar_disponibilidad()
        try:
            total = self._obtener_total_confirmado()
        except DatosInvalidosError as exc:
            raise ReservaInvalidaError("No se pudo recuperar el precio confirmado.") from exc
        else:
            LOGGER.info("Reserva procesada: %s | total=%s", self.id, total)
            return total
        finally:
            LOGGER.info("Fin del procesamiento de reserva %s", self.id)

    def resumen(self):
        """Resume identificador, cliente, servicio, estado y costo aplicado."""
        return (f"{self.id[:8]} | {self.cliente.nombre} | {self.servicio.nombre} | "
                f"{self.estado.value} | ${self.total}")


class GestorReservas:
    """Administra la creación, consulta y cancelación de reservas."""

    def __init__(self):
        self._reservas = []

    @property
    def reservas(self):
        """Devuelve una vista inmutable de las reservas creadas."""
        return tuple(self._reservas)

    def crear(self, cliente, servicio, duracion_horas):
        """Crea una reserva pendiente y la agrega solo si es válida."""
        reserva = Reserva(cliente, servicio, duracion_horas)
        self._reservas.append(reserva)
        return reserva

    def buscar(self, identificador):
        """Busca una reserva por ID y registra el fallo si no existe."""
        for reserva in self._reservas:
            if reserva.id == identificador:
                return reserva
        LOGGER.error("Búsqueda de reserva fallida; ID inexistente: %s", identificador)
        raise LookupError(f"Reserva inexistente: {identificador}")

    def cancelar(self, identificador, motivo="Sin especificar"):
        """Localiza una reserva y solicita su cancelación."""
        return self.buscar(identificador).cancelar(motivo)
