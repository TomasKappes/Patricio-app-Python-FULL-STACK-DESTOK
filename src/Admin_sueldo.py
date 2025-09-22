import sys
import matplotlib.pyplot as plt
from PyQt6.QtWidgets import (
    QApplication, QWidget, QPushButton, QVBoxLayout, QLineEdit, QLabel, QMessageBox
)
from PyQt6.QtGui import QIcon
# finanzas contiene de contructor la logica de porcentajes
class Finanzas():
    def __init__(self):
        self.porcentajes = {
            "Alquiler": 0.35,
            "Comida": 0.30,
            "Ahorro": 0.15,
            "Servicios": 0.10,
            "Ocio": 0.10
        }

    def calcularPresupuesto(self, sueldo: float) -> dict:
        distribucion = {}
        for seccion, porcentaje in self.porcentajes.items():
            distribucion[seccion] = round(sueldo * porcentaje, 2)
        return distribucion

#creamos clase graficos con sus metodos
class Graficos:
    def __init__(self, datos: dict):
        self.datos = datos

    def barras(self):
        categorias = list(self.datos.keys())
        valores = list(self.datos.values())
        plt.bar(categorias, valores)
        plt.title('Gráfico barras distribución de sueldo')
        plt.ylabel('$ Monto')
        plt.xlabel('Categoría')
        plt.show()

    def circular(self):
     plt.figure()  # crea una figura nueva
     categorias = list(self.datos.keys())
     valores = list(self.datos.values())
     plt.pie(valores, labels=categorias, autopct=lambda pct: f"${int(round(pct*sum(valores)/100))}")
     plt.title('Gráfico circular distribución de sueldo')
     plt.show()
    
#creamos interfaz administrador de sueldo
class AdminSueldo(QWidget):
    def __init__(self):
        super().__init__()
        self.inicializador()

    def inicializador(self):
        self.setGeometry(100, 100, 350, 350)
        self.setWindowTitle("Administrador sueldo")
        self.setWindowIcon(QIcon("assets/icon.png"))
        self.setStyleSheet("""
            QWidget {
                background-color: #2c3e50;
                color: #ecf0f1;
                font-family: Segoe UI, Arial;
                font-size: 12pt;
            }

            QLabel {
                font-weight: bold;
            }

            QLineEdit {
                background-color: #34495e;
                border: 1px solid #1abc9c;
                border-radius: 6px;
                padding: 6px;
                color: white;
            }

            QLineEdit:focus {
                border: 2px solid #16a085;
                background-color: #3d566e;
            }

            QCheckBox {
                spacing: 8px;
            }

            QPushButton {
                background-color: #1abc9c;
                border: none;
                border-radius: 8px;
                padding: 8px;
                font-weight: bold;
                color: white;
            }

            QPushButton:hover {
                background-color: #16a085;
            }

            QPushButton:pressed {
                background-color: #0e6655;
            }
        """)

        # Objeto finanzas
        self.finanzas = Finanzas()
        self.resultado = None  # se actualizará cuando el usuario ponga su sueldo

        # Entrada de sueldo
        self.label = QLabel("Ingrese su sueldo:")
        self.sueldoInput = QLineEdit()
        self.btnCalcular = QPushButton("Calcular presupuesto")
        self.btnCalcular.clicked.connect(self.calcular_presupuesto)

        # Botones de gráficos (se desactivan al inicio)
        self.graficoBarra = QPushButton('Crear gráfico barras')
        self.graficoCircular = QPushButton('Crear gráfico circular')
        self.graficoBarra.setEnabled(False)
        self.graficoCircular.setEnabled(False)

        # Conexión de botones
        self.graficoBarra.clicked.connect(self.mostrar_barras)
        self.graficoCircular.clicked.connect(self.mostrar_circular)

        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.sueldoInput)
        layout.addWidget(self.btnCalcular)
        layout.addWidget(self.graficoBarra)
        layout.addWidget(self.graficoCircular)
        self.setLayout(layout)

#creamos objeto graficos
    def calcular_presupuesto(self):
        try:
            sueldo = float(self.sueldoInput.text())
            self.resultado = self.finanzas.calcularPresupuesto(sueldo)
            self.graficos = Graficos(self.resultado)

            # Activo botones de gráficos
            self.graficoBarra.setEnabled(True)
            self.graficoCircular.setEnabled(True)

            QMessageBox.information(self, "Éxito", "Presupuesto calculado correctamente")
        except ValueError:
            QMessageBox.warning(self, "Error", "Ingrese un número válido como sueldo")

#mostramos
    def mostrar_barras(self):
        if self.resultado:
            self.graficos.barras()

    def mostrar_circular(self):
        if self.resultado:
            self.graficos.circular()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = AdminSueldo()
    ventana.show()
    sys.exit(app.exec())
