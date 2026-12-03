import os
import sys
from PyQt6.QtWidgets import QApplication

from modeloHotel import Hotel
from vistaHotel import VistaHotel
from controladorHotel import ControladorHotel

CARPETA = os.path.dirname(os.path.abspath(__file__))

app = QApplication(sys.argv)
with open(os.path.join(CARPETA, "estilo.qss"), encoding="utf-8") as f:
    app.setStyleSheet(f.read())

modelo = Hotel()
vista = VistaHotel()
controlador = ControladorHotel(modelo, vista)

vista.show()
codigo_salida = app.exec()
modelo.guardar()          
sys.exit(codigo_salida)
