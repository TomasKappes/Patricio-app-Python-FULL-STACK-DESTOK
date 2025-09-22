import sys
from PyQt6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton,
    QTextEdit, QVBoxLayout, QMessageBox, QApplication
)
from PyQt6.QtGui import QPixmap, QIcon, QTextCursor
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from openai import OpenAI
from api_key import get_api_key
from Admin_sueldo import *
import re

# ------------------ Worker IA ------------------
class WorkerIA(QThread):
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, historial, api_key=None):
        super().__init__()
        self.historial = historial
        self.api_key = api_key
        self.client = None
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key)

    def set_api_key(self, api_key):
        self.api_key = api_key
        self.client = OpenAI(api_key=self.api_key)

    def set_prompt(self, historial):
        self.historial = historial

    def run(self):
        if not self.client:
            self.error.emit("API Key no configurada.")
            return
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=self.historial,
                stream=False
            )
            contenido = response.choices[0].message.content
            self.finished.emit(contenido)
        except Exception as e:
            self.error.emit(str(e))
        finally:
            self.deleteLater()

# ------------------ Main Windows ------------------
class MainWindows(QWidget):
    def __init__(self):
        super().__init__()
        self.api_key = get_api_key()
        if not self.api_key:
            QMessageBox.critical(self, "API Key requerida",
                                 "Por favor, configura tu API Key antes de usar la IA.")
            return

        self.historial = [
            {
                "role": "system",
                "content": (
                    "Eres un asesor financiero profesional con 20 años de experiencia. "
                    "Tu nombre es Patricio. "
                    "Usa ejemplos prácticos y claros. "
                    "Si la pregunta del usuario no tiene que ver con finanzas, avísale educadamente."
                )
            }
        ]
        self.inicializadorUI()
        self.presentacionIA()

    def inicializadorUI(self):
        self.setGeometry(100,100,1050,700)
        self.setWindowTitle("Consejero Financiero IA")
        self.setWindowIcon(QIcon("assets/icon.png"))
        layout = QVBoxLayout(self)

        # Imagen
        self.image_label = QLabel(self)
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pixmap = QPixmap('assets/img.jpg')
        if not pixmap.isNull():
            self.image_label.setPixmap(pixmap.scaled(300,220,Qt.AspectRatioMode.KeepAspectRatio))
        layout.addWidget(self.image_label)

        # Input
        self.input_text = QLineEdit(self)
        self.input_text.setPlaceholderText("Escribe tu pregunta financiera...")
        layout.addWidget(self.input_text)
        self.input_text.returnPressed.connect(self.consultarIA)

        # Botones
        self.ask_button = QPushButton("Consultar IA")
        layout.addWidget(self.ask_button)
        self.ask_button.clicked.connect(self.consultarIA)

        self.graf_button = QPushButton("Administrador de sueldo")
        layout.addWidget(self.graf_button)
        self.graf_button.clicked.connect(self.Grafsueldo)

        self.new_chat_button = QPushButton("Nueva conversación")
        layout.addWidget(self.new_chat_button)
        self.new_chat_button.clicked.connect(self.nueva_conversacion)

        # Estado
        self.label_status = QLabel("")
        self.label_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.label_status)

        # Output
        self.output_text = QTextEdit(self)
        self.output_text.setReadOnly(True)
        layout.addWidget(self.output_text)
        
        cursor = self.output_text.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.Start)  # Start del documento
        self.output_text.setTextCursor(cursor)

        # Estilo
        self.setStyleSheet("""
            QWidget {background-color:#2c3e50;color:#ecf0f1;font-size:11pt;}
            QLineEdit {background-color:#34495e;color:white;border-radius:6px;padding:6px;}
            QPushButton {background-color:#1abc9c;color:white;border-radius:8px;padding:8px;}
            QTextEdit {background-color:#34495e;color:#ecf0f1;border-radius:6px;padding:6px;}
        """)
        self.show()

  #Presentacion de patricio 
    def presentacionIA(self):
        self.output_text.append("<i>Espere un momento, Patricio se está presentando...</i>")
        self.worker = WorkerIA(self.historial + [{"role":"user","content":"Preséntate como Patricio"}],
                               api_key=self.api_key)
        self.worker.finished.connect(lambda contenido: self.mostrar_presentacion(contenido))
        self.worker.error.connect(self.mostrarError)
        self.worker.start()

    def mostrar_presentacion(self, contenido):
        self.output_text.clear()
        self.output_text.append(contenido)
        self.label_status.setText("✅ Listo")
   #consulta patricio
    def consultarIA(self):
      pregunta = self.input_text.text().strip()
      if not pregunta:
        QMessageBox.warning(self, "Aviso", "Por favor, escribe una pregunta.")
        return

      self.label_status.setText("Consultando IA...")
      self.ask_button.setEnabled(False)

    # Limpiar y preparar encabezado
      self.output_text.clear()
      self.output_text.append(f"<b>Usuario:</b> {pregunta}<br><b>IA (Patricio):</b> ")

    # Crear el worker
      self.worker = WorkerIA(self.historial + [{"role": "user", "content": pregunta}],
                           api_key=self.api_key)
      self.worker.finished.connect(lambda contenido: self.finalizarRespuesta(pregunta, contenido))
      self.worker.error.connect(self.mostrarError)
      self.worker.start()
     
    def finalizarRespuesta(self, pregunta, contenido):
     self.label_status.setText("✅ Respuesta recibida")
     contenido = re.sub(r'(\d+\.)', r'\n\1', contenido)
     self.output_text.append(contenido)
     
    # Mover el scroll al inicio del documento
     cursor = self.output_text.textCursor()
     cursor.movePosition(QTextCursor.MoveOperation.Start)
     self.output_text.setTextCursor(cursor)

    # Actualizar historial y limpiar input
     self.historial.append({"role": "user", "content": pregunta})
     self.historial.append({"role": "assistant", "content": contenido})
     self.input_text.clear()
     self.ask_button.setEnabled(True)
     
    def nueva_conversacion(self):
        self.historial = [self.historial[0]]
        self.output_text.clear()
        self.label_status.setText("")
        self.output_text.append("<i>Nueva conversación iniciada con Patricio.</i>")

    def mostrarError(self,error_msg):
        self.label_status.setText("❌ Error en la consulta")
        QMessageBox.critical(self,"Error",f"No se pudo conectar con la IA:\n{error_msg}")
        self.ask_button.setEnabled(True)

    def Grafsueldo(self):
        self.ventana = AdminSueldo()
        self.ventana.show()

# ------------------ Ejecución ------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = MainWindows()
    sys.exit(app.exec())

