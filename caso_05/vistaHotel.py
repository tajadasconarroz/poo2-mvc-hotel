import os
from PyQt6 import uic
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QMainWindow, QMessageBox, QTableWidgetItem, QHeaderView, QAbstractItemView
)
from PyQt6.QtCore import Qt

RUTA_UI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hotel.ui")


class VistaHotel(QMainWindow):
    """Vista: solo muestra datos y lee lo que escribe el usuario. No tiene reglas del negocio."""

    def __init__(self):
        super().__init__()
        uic.loadUi(RUTA_UI, self)
        for tabla in (self.tabla_tipos, self.tabla_reservas):
            tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
            tabla.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)

    # Formulario: tipos de habitación
    def leer_tipo(self):
        return (
            self.txt_tipo.text(),
            self.txt_precio.text(),
            self.txt_disponibles.text(),
        )

    def limpiar_tipo(self):
        for campo in (self.txt_tipo, self.txt_precio, self.txt_disponibles):
            campo.clear()
            self.marcar_error(campo, False)
        self.txt_tipo.setFocus()

    # Formulario: reservas
    def leer_reserva(self):
        return (
            self.cmb_tipo.currentData(),
            self.txt_cantidad.text(),
            self.txt_noches.text(),
        )

    def limpiar_reserva(self):
        for campo in (self.txt_cantidad, self.txt_noches):
            campo.clear()
            self.marcar_error(campo, False)
        self.lbl_total.setText("$0.00")

    def mostrar_total(self, total):
        self.lbl_total.setText(f"${total:,.2f}")

    def llenar_combo(self, opciones):
        """opciones: lista de (texto, codigo). Conserva la selección si se puede."""
        actual = self.cmb_tipo.currentData()
        self.cmb_tipo.blockSignals(True)
        self.cmb_tipo.clear()
        for texto, codigo in opciones:
            self.cmb_tipo.addItem(texto, codigo)
        indice = self.cmb_tipo.findData(actual)
        self.cmb_tipo.setCurrentIndex(indice if indice >= 0 else 0)
        self.cmb_tipo.blockSignals(False)

    # Tablas
    def _llenar_tabla(self, tabla, filas, alinear_centro=()):
        tabla.setRowCount(0)
        for fila in filas:
            r = tabla.rowCount()
            tabla.insertRow(r)
            for c, valor in enumerate(fila):
                item = QTableWidgetItem(str(valor))
                if c in alinear_centro:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                tabla.setItem(r, c, item)

    def mostrar_tipos(self, filas):
        self._llenar_tabla(self.tabla_tipos, filas, alinear_centro=(0, 3))

    def mostrar_reservas(self, filas):
        self._llenar_tabla(self.tabla_reservas, filas, alinear_centro=(0, 2, 3, 6))
        for r in range(self.tabla_reservas.rowCount()):
            if self.tabla_reservas.item(r, 6).text() == "Anulada":
                for c in range(self.tabla_reservas.columnCount()):
                    self.tabla_reservas.item(r, c).setForeground(QColor("#9AA0B4"))

    def reserva_seleccionada(self):
        """Devuelve (número, estado) de la reserva elegida en la tabla, o None."""
        fila = self.tabla_reservas.currentRow()
        if fila < 0 or self.tabla_reservas.item(fila, 0) is None:
            return None
        return (
            int(self.tabla_reservas.item(fila, 0).text()),
            self.tabla_reservas.item(fila, 6).text(),
        )

    def habilitar_anular(self, habilitado):
        self.btn_eliminar.setEnabled(habilitado)

    # Mensajes
    def marcar_error(self, campo, hay_error):
        """Activa el borde rojo definido en estilo.qss: QLineEdit[error="true"]."""
        campo.setProperty("error", "true" if hay_error else "false")
        campo.style().unpolish(campo)
        campo.style().polish(campo)

    def mostrar_mensaje(self, texto):
        self.statusbar.showMessage(texto, 6000)

    def mostrar_error(self, texto):
        QMessageBox.warning(self, "Advertencia", str(texto))

    def confirmar(self, texto):
        r = QMessageBox.question(
            self, "Confirmar", texto,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        return r == QMessageBox.StandardButton.Yes
