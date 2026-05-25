"""Componentes reutilizables de la interfaz Tkinter."""
import re
import tkinter as tk
from tkinter import ttk, messagebox

from typing import Callable

from security.validators import CEDULA_MAX_DIGITOS, PATRON_NOMBRE


def mostrar_error(mensaje: str) -> None:
  messagebox.showerror("Error", mensaje)


def mostrar_info(mensaje: str) -> None:
  messagebox.showinfo("Información", mensaje)


def ejecutar_accion(ok: bool, mensaje: str, al_exito: Callable | None = None) -> None:
  """Muestra el resultado de una acción del controlador."""
  if ok:
    mostrar_info(mensaje)
    if al_exito:
      al_exito()
  else:
    mostrar_error(mensaje)


def crear_tabla(parent, columnas: list[str], altura: int = 10) -> ttk.Treeview:
  marco = ttk.Frame(parent)
  marco.pack(fill=tk.BOTH, expand=True, pady=5)

  tabla = ttk.Treeview(marco, columns=columnas, show="headings", height=altura)
  for col in columnas:
    tabla.heading(col, text=col)
    tabla.column(col, width=120, anchor=tk.W)

  scroll = ttk.Scrollbar(marco, orient=tk.VERTICAL, command=tabla.yview)
  tabla.configure(yscrollcommand=scroll.set)
  tabla.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
  scroll.pack(side=tk.RIGHT, fill=tk.Y)
  return tabla


def llenar_tabla(tabla: ttk.Treeview, filas: list[tuple]) -> None:
  tabla.delete(*tabla.get_children())
  for valores in filas:
    tabla.insert("", tk.END, values=valores)


def id_desde_combo(combo: ttk.Combobox) -> int:
  return int(combo.get().split(" - ")[0])


def opciones_combo(usuarios: list[dict]) -> list[str]:
  return [f"{u['id']} - {u['nombre']}" for u in usuarios]


def titulo(parent, texto: str, ayuda: str = "") -> None:
  ttk.Label(parent, text=texto, font=("Segoe UI", 12, "bold")).pack(anchor=tk.W)
  if ayuda:
    ttk.Label(parent, text=ayuda, foreground="gray").pack(anchor=tk.W, pady=(0, 8))


def _entrada_filtrada(parent, width: int, filtro) -> ttk.Entry:
  entrada = ttk.Entry(parent, width=width)
  entrada.config(validate="key", validatecommand=(entrada.register(filtro), "%P"))
  return entrada


def crear_entrada_cedula(parent, width: int = 15) -> ttk.Entry:
  """Campo de cédula: solo dígitos, máximo 8."""
  return _entrada_filtrada(
    parent,
    width,
    lambda p: p == "" or (p.isdigit() and len(p) <= CEDULA_MAX_DIGITOS),
  )


def crear_entrada_nombre(parent, width: int = 18) -> ttk.Entry:
  """Campo de nombre: solo letras y espacios."""
  return _entrada_filtrada(
    parent,
    width,
    lambda p: p == "" or bool(PATRON_NOMBRE.match(p)),
  )


def crear_entrada_fecha(parent, width: int = 12) -> ttk.Entry:
  """Campo de fecha: dígitos y guiones (AAAA-MM-DD)."""
  return _entrada_filtrada(
    parent,
    width,
    lambda p: p == "" or (len(p) <= 10 and bool(re.match(r"^[\d-]*$", p))),
  )


def crear_entrada_hora(parent, width: int = 8) -> ttk.Entry:
  """Campo de hora: dígitos y dos puntos (HH:MM)."""
  return _entrada_filtrada(
    parent,
    width,
    lambda p: p == "" or (len(p) <= 5 and bool(re.match(r"^[\d:]*$", p))),
  )
