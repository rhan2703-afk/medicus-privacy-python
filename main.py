"""
Privacy Medicus - Sistema de gestión de citas médicas
Arquitectura MVC | RBAC | Cifrado de historias clínicas
"""
import sys
from pathlib import Path

# Permite ejecutar desde la raíz del proyecto
sys.path.insert(0, str(Path(__file__).resolve().parent))

from config.settings import LOG_SISTEMA
from models.database import inicializar_bd
from security.audit_logger import registrar
from views.login_view import LoginView
from views.main_view import MainView


def abrir_principal(sesion: dict) -> None:
  app = MainView(sesion, al_cerrar_sesion=iniciar_aplicacion)
  app.mainloop()


def iniciar_aplicacion() -> None:
  login = LoginView(al_iniciar_sesion=abrir_principal)
  login.mainloop()


if __name__ == "__main__":
  inicializar_bd()
  registrar(LOG_SISTEMA, "Sistema iniciado", "Aplicación Privacy Medicus en ejecución")
  iniciar_aplicacion()
