"""Vista de inicio de sesión."""
import tkinter as tk
from tkinter import ttk

from controllers.auth_controller import AuthController
from views.components import mostrar_error

USUARIOS_DEMO = [
  ("Administrador", "admin", "admin123"),
  ("Recepcionista", "recepcion", "recep123"),
  ("Médico", "dr.garcia", "medico123"),
  ("Estudiante", "estudiante1", "est123"),
]


class LoginView(tk.Tk):
  def __init__(self, al_iniciar_sesion):
    super().__init__()
    self.al_iniciar_sesion = al_iniciar_sesion
    self.auth = AuthController()

    self.title("Privacy Medicus - Inicio de sesión")
    self.geometry("500x480")
    self.minsize(480, 460)
    self.resizable(True, False)

    self._construir()

  def _construir(self) -> None:
    marco = ttk.Frame(self, padding=28)
    marco.pack(fill=tk.BOTH, expand=True)

    ttk.Label(marco, text="Privacy Medicus", font=("Segoe UI", 18, "bold")).pack(pady=(0, 4))
    ttk.Label(marco, text="Gestión de citas con RBAC y cifrado").pack(pady=(0, 22))

    ttk.Label(marco, text="Usuario:").pack(anchor=tk.W)
    self.entry_usuario = ttk.Entry(marco, width=42)
    self.entry_usuario.pack(fill=tk.X, pady=(4, 12))

    ttk.Label(marco, text="Contraseña:").pack(anchor=tk.W)
    self.entry_contrasena = ttk.Entry(marco, width=42, show="*")
    self.entry_contrasena.pack(fill=tk.X, pady=(4, 18))
    self.entry_contrasena.bind("<Return>", lambda _e: self._login())

    ttk.Button(marco, text="Ingresar", command=self._login).pack(pady=(0, 20))

    demo = ttk.LabelFrame(marco, text="Usuarios de prueba", padding=12)
    demo.pack(fill=tk.X)

    for rol, usuario, clave in USUARIOS_DEMO:
      fila = ttk.Frame(demo)
      fila.pack(fill=tk.X, pady=3)
      ttk.Label(fila, text=f"{rol}:", width=14, font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
      ttk.Label(
        fila,
        text=f"Usuario: {usuario}    Contraseña: {clave}",
        font=("Segoe UI", 9),
      ).pack(side=tk.LEFT)

  def _login(self) -> None:
    ok, mensaje, sesion = self.auth.iniciar_sesion(
      self.entry_usuario.get(),
      self.entry_contrasena.get(),
    )
    if ok:
      self.destroy()
      self.al_iniciar_sesion(sesion)
    else:
      mostrar_error(mensaje)
