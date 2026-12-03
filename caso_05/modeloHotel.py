import os
from datetime import datetime

CARPETA = os.path.dirname(os.path.abspath(__file__))
archivo_habitaciones = os.path.join(CARPETA, "habitaciones.txt")
archivo_reservas = os.path.join(CARPETA, "reservas.txt")


class TipoHabitacion:
    def __init__(self, codigo, tipo, precio, disponibles):
        tipo_limpio = tipo.strip()
        if not tipo_limpio:
            raise ValueError("Debe contener un nombre de tipo de habitacion")
        if "," in tipo_limpio:
            raise ValueError("El nombre del tipo de habitacion no puede contener comas")
        if precio <= 0:
            raise ValueError("El precio debe ser mayor a 0")
        if disponibles < 0:
            raise ValueError("La cantidad de habitaciones disponibles no puede ser negativa")

        self.codigo = codigo
        self.tipo = tipo_limpio
        self.precio = precio
        self.disponibles = disponibles

    def a_linea(self):
        return f"{self.codigo},{self.tipo},{self.precio},{self.disponibles}\n"

    def __str__(self):
        return f"{self.codigo:<6} | {self.tipo:<16} | ${self.precio:<9.2f} | {self.disponibles}"


class Reserva:
    def __init__(self, numero, codigo_tipo, habitaciones, noches, total, fecha, estado="Activa"):
        self.numero = numero
        self.codigo_tipo = codigo_tipo
        self.habitaciones = habitaciones
        self.noches = noches
        self.total = total
        self.fecha = fecha
        self.estado = estado

    def a_linea(self):
        return (
            f"{self.numero},{self.codigo_tipo},{self.habitaciones},"
            f"{self.noches},{self.total},{self.fecha},{self.estado}\n"
        )

    def __str__(self):
        return (
            f"{self.numero:<4} | {self.codigo_tipo:<6} | {self.habitaciones:<5} | "
            f"{self.noches:<6} | ${self.total:<8.2f} | {self.fecha:<16} | {self.estado}"
        )


class Hotel:
    def __init__(self):
        self.habitaciones = []
        self.reservas = []
        self.cargar()

    def registrar(self, tipo, precio, disponibles):
        if disponibles <= 0:
            raise ValueError("La cantidad de habitaciones disponibles debe ser mayor a 0")
        codigo = len(self.habitaciones) + 1
        nuevo = TipoHabitacion(codigo, tipo, precio, disponibles)
        self.habitaciones.append(nuevo)
        return nuevo

    def buscar_por_codigo(self, codigo):
        for hab in self.habitaciones:
            if hab.codigo == codigo:
                return hab
        return None

    def buscar(self, texto):
        texto_limpio = texto.strip().lower()
        if not texto_limpio:
            raise ValueError("Debe ingresar un texto para buscar")
        return [hab for hab in self.habitaciones if texto_limpio in hab.tipo.lower()]

    def reservar(self, codigo_tipo, cantidad, noches):
        tipo_hab = self.buscar_por_codigo(codigo_tipo)
        if tipo_hab is None:
            raise ValueError("No existe ese código")
        if cantidad <= 0:
            raise ValueError("La cantidad de habitaciones a reservar debe ser mayor a 0")
        if not (1 <= noches <= 15):
            raise ValueError("Las noches deben estar entre 1 y 15")
        if cantidad > tipo_hab.disponibles:
            raise ValueError("No hay suficientes habitaciones disponibles")

        total = cantidad * tipo_hab.precio * noches
        tipo_hab.disponibles -= cantidad

        numero = len(self.reservas) + 1
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
        reserva = Reserva(numero, codigo_tipo, cantidad, noches, total, fecha, "Activa")
        self.reservas.append(reserva)
        return reserva, tipo_hab

    def anular(self, numero_reserva):
        reserva = None
        for r in self.reservas:
            if r.numero == numero_reserva:
                reserva = r
                break

        if reserva is None:
            raise ValueError("Número de reserva no encontrado")
        if reserva.estado == "Anulada":
            raise ValueError("La reserva ya está anulada")

        reserva.estado = "Anulada"
        tipo_hab = self.buscar_por_codigo(reserva.codigo_tipo)
        if tipo_hab is not None:
            tipo_hab.disponibles += reserva.habitaciones

        return reserva, tipo_hab

    def reporte(self):
        return {
            "tipos_registrados": len(self.habitaciones),
            "habitaciones_libres": sum(h.disponibles for h in self.habitaciones),
            "reservas_activas": sum(1 for r in self.reservas if r.estado == "Activa"),
            "reservas_anuladas": sum(1 for r in self.reservas if r.estado == "Anulada"),
            "ingresos": sum(r.total for r in self.reservas if r.estado == "Activa"),
            "sin_disponibilidad": [h.tipo for h in self.habitaciones if h.disponibles == 0],
        }

    def guardar(self):
        with open(archivo_habitaciones, "w", encoding="utf-8") as f:
            for h in self.habitaciones:
                f.write(h.a_linea())

        with open(archivo_reservas, "w", encoding="utf-8") as f:
            for r in self.reservas:
                f.write(r.a_linea())

    def cargar(self):
        self.habitaciones = []
        try:
            with open(archivo_habitaciones, "r", encoding="utf-8") as f:
                for linea in f:
                    if linea.strip():
                        cod, tipo, precio, disp = linea.strip().split(",")
                        self.habitaciones.append(
                            TipoHabitacion(int(cod), tipo, float(precio), int(disp))
                        )
        except FileNotFoundError:
            self.habitaciones = [
                TipoHabitacion(1, "Simple", 35.00, 10),
                TipoHabitacion(2, "Doble", 55.00, 8),
                TipoHabitacion(3, "Suite", 90.00, 3),
            ]

        self.reservas = []
        try:
            with open(archivo_reservas, "r", encoding="utf-8") as f:
                for linea in f:
                    if linea.strip():
                        num, cod_t, habs, noches, total, fecha, estado = linea.strip().split(",")
                        self.reservas.append(
                            Reserva(
                                int(num),
                                int(cod_t),
                                int(habs),
                                int(noches),
                                float(total),
                                fecha,
                                estado,
                            )
                        )
        except FileNotFoundError:
            self.reservas = []