"""Ventana principal según el rol del usuario (MVC - Vista)."""
import tkinter as tk
from tkinter import ttk

from controllers.auth_controller import AuthController
from views.panels.admin_panel import AdminPanel
from views.panels.doctor_panel import DoctorPanel
from views.panels.receptionist_panel import ReceptionistPanel
from views.panels.student_panel import StudentPanel


class MainView(tk.Tk):
  def __init__(self, sesion: dict, al_cerrar_sesion):
    super().__init__()
    self.sesion = sesion
    self.al_cerrar_sesion = al_cerrar_sesion

    self.title(f"Privacy Medicus - {sesion['nombre']} ({sesion['rol']})")
    self.geometry("900x650")
    self.minsize(800, 550)

    self._construir()
    self.protocol("WM_DELETE_WINDOW", self._cerrar_sesion)

  def _construir(self) -> None:
    barra = ttk.Frame(self, padding=8)
    barra.pack(fill=tk.X)
    ttk.Label(
      barra,
      text=f"Sesión: {self.sesion['nombre']}  |  Rol: {self.sesion['rol']}",
      font=("Segoe UI", 10, "bold"),
    ).pack(side=tk.LEFT)
    ttk.Button(barra, text="Cerrar sesión", command=self._cerrar_sesion).pack(side=tk.RIGHT)

    self.contenedor = ttk.Frame(self)
    self.contenedor.pack(fill=tk.BOTH, expand=True)

    panel = self._panel_por_rol()
    panel.pack(fill=tk.BOTH, expand=True)

  def _panel_por_rol(self) -> ttk.Frame:
    rol = self.sesion["rol"]
    mapa = {
      "administrador": AdminPanel,
      "recepcionista": ReceptionistPanel,
      "medico": DoctorPanel,
      "estudiante": StudentPanel,
    }
    clase = mapa.get(rol)
    if not clase:
      marco = ttk.Frame(self.contenedor, padding=20)
      ttk.Label(marco, text=f"Rol no configurado: {rol}").pack()
      return marco
    return clase(self.contenedor, self.sesion)

  def _cerrar_sesion(self) -> None:
    AuthController.cerrar_sesion(self.sesion)
    self.destroy()
    self.al_cerrar_sesion()
