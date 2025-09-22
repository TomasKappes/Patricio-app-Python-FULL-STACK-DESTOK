import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QLabel, QWidget, QLineEdit, QPushButton,
    QMessageBox, QCheckBox, QVBoxLayout, QFormLayout
)
from dotenv import load_dotenv
# creamos validacion de api y sus metodos
class ApiConfigWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Configurar API de OpenAI")
        self.setGeometry(600, 300, 400, 150)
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
        self.setup_ui()
#campo donde insertamos la api
    def setup_ui(self):
        layout = QVBoxLayout()
        self.label = QLabel("Pega tu API Key de OpenAI:")
        layout.addWidget(self.label)

        self.api_input = QLineEdit()
        self.api_input.setPlaceholderText("sk-xxxx...")
        layout.addWidget(self.api_input)

        self.save_button = QPushButton("Guardar API Key")
        self.save_button.clicked.connect(self.save_api_key)
        layout.addWidget(self.save_button)

        self.setLayout(layout)

    def save_api_key(self):
        api_key = self.api_input.text().strip()
        if not api_key:
            QMessageBox.warning(self, "Error", "La API Key no puede estar vacía")
            return

        # Crear archivo .env con la API Key
        with open(".env", "w") as f:
            f.write(f"OPENAI_API_KEY={api_key}\n")

        QMessageBox.information(self, "Éxito", "API Key guardada correctamente\nPor favor, reinicia la aplicación para continuar.")
        self.close()  # Cierra la ventana y se puede continuar con MainWindows

# Función para cargar la API Key
def get_api_key():
    if os.path.exists(".env"):
        load_dotenv()
        from os import getenv
        return getenv("OPENAI_API_KEY")
    return None



