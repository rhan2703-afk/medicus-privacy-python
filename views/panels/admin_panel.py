"""Panel del administrador - gestión de usuarios y logs."""
import tkinter as tk
from tkinter import messagebox, ttk

from config.settings import ROLES_VALIDOS
from controllers.log_controller import LogController
from controllers.user_controller import UserController
from views.components import (
  crear_entrada_cedula,
  crear_entrada_nombre,
  crear_tabla,
  ejecutar_accion,
  llenar_tabla,
  mostrar_error,
)


class AdminPanel(ttk.Frame):
  def __init__(self, parent, sesion: dict):
    super().__init__(parent, padding=10)
    self.sesion = sesion
    self.ctrl = UserController(sesion)
    self.log_ctrl = LogController(sesion)
    self.usuario_seleccionado_id = None
    self._construir()

  def _construir(self) -> None:
    notebook = ttk.Notebook(self)
    notebook.pack(fill=tk.BOTH, expand=True)

    pest_usuarios = ttk.Frame(notebook, padding=5)
    pest_logs = ttk.Frame(notebook, padding=5)
    notebook.add(pest_usuarios, text="Usuarios")
    notebook.add(pest_logs, text="Logs del sistema")

    self._pestaña_usuarios(pest_usuarios)
    self._pestaña_logs(pest_logs)

  def _pestaña_usuarios(self, parent: ttk.Frame) -> None:
    ttk.Label(parent, text="Gestión de usuarios", font=("Segoe UI", 12, "bold")).pack(anchor=tk.W, pady=(0, 8))

    # --- Crear ---
    marco_nuevo = ttk.LabelFrame(parent, text="Nuevo usuario", padding=10)
    marco_nuevo.pack(fill=tk.X, pady=(0, 10))

    self.entry_usuario = self._fila_entrada(marco_nuevo, "Usuario:", 18)
    self.entry_pass = self._fila_entrada(marco_nuevo, "Contraseña:", 18, ocultar=True)
    self.entry_nombre = self._fila_nombre(marco_nuevo, "Nombre:", 18)

    fila_ced = ttk.Frame(marco_nuevo)
    fila_ced.pack(fill=tk.X, pady=2)
    ttk.Label(fila_ced, text="Cédula *:", width=12).pack(side=tk.LEFT)
    self.entry_cedula = crear_entrada_cedula(fila_ced)
    self.entry_cedula.pack(side=tk.LEFT, padx=5)

    fila_rol = ttk.Frame(marco_nuevo)
    fila_rol.pack(fill=tk.X, pady=2)
    ttk.Label(fila_rol, text="Rol:", width=12).pack(side=tk.LEFT)
    self.combo_rol_nuevo = ttk.Combobox(fila_rol, values=list(ROLES_VALIDOS), width=16, state="readonly")
    self.combo_rol_nuevo.pack(side=tk.LEFT, padx=5)
    self.combo_rol_nuevo.current(3)

    ttk.Button(marco_nuevo, text="Crear usuario", command=self._crear).pack(pady=(8, 0))

    # --- Lista y edición ---
    marco_lista = ttk.LabelFrame(parent, text="Usuarios registrados", padding=10)
    marco_lista.pack(fill=tk.BOTH, expand=True)

    self.tabla = crear_tabla(marco_lista, ["ID", "Usuario", "Nombre", "Cédula", "Rol"], altura=5)
    self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)

    marco_editar = ttk.LabelFrame(marco_lista, text="Modificar seleccionado", padding=10)
    marco_editar.pack(fill=tk.X, pady=(10, 0))

    self.lbl_seleccion = ttk.Label(marco_editar, text="Seleccione un usuario.", foreground="gray")
    self.lbl_seleccion.pack(anchor=tk.W, pady=(0, 6))

    self.entry_edit_usuario = self._fila_entrada(marco_editar, "Usuario:", 22, prefijo=16)
    self.entry_edit_nombre = self._fila_nombre(marco_editar, "Nombre:", 22, prefijo=16)

    fila_ec = ttk.Frame(marco_editar)
    fila_ec.pack(fill=tk.X, pady=2)
    ttk.Label(fila_ec, text="Cédula *:", width=16).pack(side=tk.LEFT)
    self.entry_edit_cedula = crear_entrada_cedula(fila_ec, width=22)
    self.entry_edit_cedula.pack(side=tk.LEFT, padx=5)

    fila_er = ttk.Frame(marco_editar)
    fila_er.pack(fill=tk.X, pady=2)
    ttk.Label(fila_er, text="Rol:", width=16).pack(side=tk.LEFT)
    self.combo_rol_edit = ttk.Combobox(fila_er, values=list(ROLES_VALIDOS), width=20, state="readonly")
    self.combo_rol_edit.pack(side=tk.LEFT, padx=5)

    self.entry_edit_pass = self._fila_entrada(
      marco_editar, "Contraseña nueva:", 22, ocultar=True, prefijo=16,
    )

    fila_btns = ttk.Frame(marco_editar)
    fila_btns.pack(fill=tk.X, pady=(10, 0))
    ttk.Button(fila_btns, text="Guardar cambios", command=self._guardar_cambios).pack(side=tk.LEFT, padx=(0, 8))
    ttk.Button(fila_btns, text="Eliminar usuario", command=self._eliminar).pack(side=tk.LEFT)

    self.actualizar_usuarios()

  def _fila_entrada(
    self,
    parent,
    etiqueta: str,
    ancho: int,
    ocultar: bool = False,
    prefijo: int = 12,
  ) -> ttk.Entry:
    fila = ttk.Frame(parent)
    fila.pack(fill=tk.X, pady=2)
    ttk.Label(fila, text=etiqueta, width=prefijo).pack(side=tk.LEFT)
    entrada = ttk.Entry(fila, width=ancho, show="*" if ocultar else "")
    entrada.pack(side=tk.LEFT, padx=5)
    return entrada

  def _fila_nombre(self, parent, etiqueta: str, ancho: int, prefijo: int = 12) -> ttk.Entry:
    fila = ttk.Frame(parent)
    fila.pack(fill=tk.X, pady=2)
    ttk.Label(fila, text=etiqueta, width=prefijo).pack(side=tk.LEFT)
    entrada = crear_entrada_nombre(fila, ancho)
    entrada.pack(side=tk.LEFT, padx=5)
    return entrada

  def _pestaña_logs(self, parent: ttk.Frame) -> None:
    filtro = ttk.Frame(parent)
    filtro.pack(fill=tk.X, pady=(0, 8))
    ttk.Label(filtro, text="Clasificación:").pack(side=tk.LEFT)
    self.combo_clasificacion = ttk.Combobox(
      filtro,
      values=list(self.log_ctrl.clasificaciones_disponibles()),
      width=22,
      state="readonly",
    )
    self.combo_clasificacion.pack(side=tk.LEFT, padx=5)
    self.combo_clasificacion.current(0)
    ttk.Button(filtro, text="Filtrar", command=self.actualizar_logs).pack(side=tk.LEFT, padx=5)

    self.tabla_logs = crear_tabla(
      parent,
      ["ID", "Fecha", "Usuario", "Rol", "Clasificación", "Acción", "Detalle", "Éxito"],
      altura=14,
    )
    self.actualizar_logs()

  def _cedula_obligatoria(self, entrada: ttk.Entry) -> bool:
    if entrada.get().strip():
      return True
    mostrar_error("La cédula es obligatoria.")
    return False

  def _crear(self) -> None:
    if not self._cedula_obligatoria(self.entry_cedula):
      return
    ejecutar_accion(
      *self.ctrl.crear_usuario(
        self.entry_usuario.get().strip(),
        self.entry_pass.get(),
        self.entry_nombre.get().strip(),
        self.combo_rol_nuevo.get(),
        self.entry_cedula.get().strip(),
      ),
      self._limpiar_formulario_crear,
    )

  def _limpiar_formulario_crear(self) -> None:
    for entrada in (self.entry_usuario, self.entry_pass, self.entry_nombre, self.entry_cedula):
      entrada.delete(0, tk.END)
    self.actualizar_usuarios()

  def _al_seleccionar(self, _event=None) -> None:
    sel = self.tabla.selection()
    if not sel:
      return
    v = self.tabla.item(sel[0], "values")
    self.usuario_seleccionado_id = int(v[0])
    self.entry_edit_usuario.delete(0, tk.END)
    self.entry_edit_usuario.insert(0, v[1])
    self.entry_edit_nombre.delete(0, tk.END)
    self.entry_edit_nombre.insert(0, v[2])
    self.entry_edit_cedula.delete(0, tk.END)
    self.entry_edit_cedula.insert(0, v[3])
    self.entry_edit_pass.delete(0, tk.END)
    if v[4] in ROLES_VALIDOS:
      self.combo_rol_edit.current(list(ROLES_VALIDOS).index(v[4]))
    self.lbl_seleccion.config(text=f"Editando: {v[2]} ({v[1]})", foreground="black")

  def _guardar_cambios(self) -> None:
    if self.usuario_seleccionado_id is None:
      mostrar_error("Seleccione un usuario.")
      return
    if not self._cedula_obligatoria(self.entry_edit_cedula):
      return
    ejecutar_accion(
      *self.ctrl.guardar_cambios(
        self.usuario_seleccionado_id,
        self.entry_edit_usuario.get().strip(),
        self.entry_edit_nombre.get().strip(),
        self.entry_edit_cedula.get().strip(),
        self.combo_rol_edit.get(),
        self.entry_edit_pass.get(),
      ),
      self._tras_guardar,
    )

  def _eliminar(self) -> None:
    if self.usuario_seleccionado_id is None:
      mostrar_error("Seleccione un usuario.")
      return
    nombre = self.entry_edit_usuario.get().strip()
    if not messagebox.askyesno("Confirmar", f"¿Eliminar al usuario '{nombre}' y sus citas asociadas?"):
      return
    ejecutar_accion(
      *self.ctrl.eliminar_usuario(self.usuario_seleccionado_id),
      self._tras_eliminar,
    )

  def _tras_guardar(self) -> None:
    self.entry_edit_pass.delete(0, tk.END)
    self.actualizar_usuarios()

  def _tras_eliminar(self) -> None:
    self.usuario_seleccionado_id = None
    self.lbl_seleccion.config(text="Seleccione un usuario.", foreground="gray")
    for entrada in (
      self.entry_edit_usuario,
      self.entry_edit_nombre,
      self.entry_edit_cedula,
      self.entry_edit_pass,
    ):
      entrada.delete(0, tk.END)
    self.actualizar_usuarios()

  def actualizar_usuarios(self) -> None:
    llenar_tabla(
      self.tabla,
      [
        (u["id"], u["usuario"], u["nombre"], u.get("cedula", ""), u["rol"])
        for u in self.ctrl.listar_usuarios()
      ],
    )

  def actualizar_logs(self) -> None:
    llenar_tabla(
      self.tabla_logs,
      [
        (
          log["id"], log["fecha"], log["usuario_nombre"], log["rol"],
          log["clasificacion"], log["accion"], log["detalle"] or "", log["exito"],
        )
        for log in self.log_ctrl.listar(self.combo_clasificacion.get())
      ],
    )
