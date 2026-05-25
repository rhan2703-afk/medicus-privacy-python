"""Panel del médico - historias clínicas cifradas."""
import tkinter as tk
from tkinter import ttk

from controllers.appointment_controller import AppointmentController
from controllers.clinical_controller import ClinicalController
from views.components import (
  crear_tabla,
  ejecutar_accion,
  id_desde_combo,
  llenar_tabla,
  opciones_combo,
  titulo,
)


class DoctorPanel(ttk.Frame):
  def __init__(self, parent, sesion: dict):
    super().__init__(parent, padding=10)
    self.citas_ctrl = AppointmentController(sesion)
    self.clinico_ctrl = ClinicalController(sesion)
    self.estudiantes = []
    self._construir()

  def _construir(self) -> None:
    titulo(
      self,
      "Médico: expedientes solo de pacientes que ha atendido",
      "Para registrar o ver historias, el estudiante debe tener una cita con usted.",
    )

    marco_reg = ttk.LabelFrame(self, text="Registrar historia clínica", padding=10)
    marco_reg.pack(fill=tk.X, pady=8)

    self.combo_estudiante = ttk.Combobox(marco_reg, width=35, state="readonly")
    fila = ttk.Frame(marco_reg)
    fila.pack(fill=tk.X, pady=2)
    ttk.Label(fila, text="Estudiante:", width=12).pack(side=tk.LEFT)
    self.combo_estudiante.pack(side=tk.LEFT, padx=5)

    self.text_diag = self._campo_texto(marco_reg, "Diagnóstico:")
    self.text_trat = self._campo_texto(marco_reg, "Tratamiento:")
    ttk.Button(marco_reg, text="Guardar (cifrar en BD)", command=self._registrar).pack(pady=5)

    marco_citas = ttk.LabelFrame(self, text="Mis citas", padding=8)
    marco_citas.pack(fill=tk.BOTH, expand=True, pady=5)
    self.tabla_citas = crear_tabla(marco_citas, ["ID", "Fecha", "Hora", "Estudiante", "Motivo", "Estado"], 5)

    marco_hist = ttk.LabelFrame(self, text="Expedientes de mis pacientes (descifrados)", padding=8)
    marco_hist.pack(fill=tk.BOTH, expand=True, pady=5)
    self.tabla_hist = crear_tabla(
      marco_hist, ["ID", "Fecha", "Estudiante", "Médico", "Diagnóstico", "Tratamiento"], 5
    )

    self._cargar_estudiantes()
    self.actualizar()

  def _campo_texto(self, parent, etiqueta: str) -> tk.Text:
    fila = ttk.Frame(parent)
    fila.pack(fill=tk.X, pady=2)
    ttk.Label(fila, text=etiqueta, width=12).pack(side=tk.LEFT, anchor=tk.N)
    caja = tk.Text(fila, width=50, height=3)
    caja.pack(side=tk.LEFT, padx=5)
    return caja

  def _cargar_estudiantes(self) -> None:
    self.estudiantes = self.clinico_ctrl.listar_estudiantes_para_registro()
    self.combo_estudiante["values"] = opciones_combo(self.estudiantes)
    if self.estudiantes:
      self.combo_estudiante.current(0)
    else:
      self.combo_estudiante.set("")

  def _registrar(self) -> None:
    if not self.estudiantes:
      from views.components import mostrar_error
      mostrar_error("No tiene pacientes atendidos. Agende una cita con el estudiante primero.")
      return

    ok, msg = self.clinico_ctrl.registrar(
      id_desde_combo(self.combo_estudiante),
      self.text_diag.get("1.0", tk.END).strip(),
      self.text_trat.get("1.0", tk.END).strip(),
    )

    def limpiar():
      self.text_diag.delete("1.0", tk.END)
      self.text_trat.delete("1.0", tk.END)
      self._cargar_estudiantes()
      self.actualizar()

    ejecutar_accion(ok, msg, limpiar if ok else None)

  def actualizar(self) -> None:
    llenar_tabla(
      self.tabla_citas,
      [
        (c["id"], c["fecha"], c["hora"], c["estudiante"], c.get("motivo", ""), c["estado"])
        for c in self.citas_ctrl.listar_para_vista()
      ],
    )
    llenar_tabla(
      self.tabla_hist,
      [
        (h["id"], h["fecha_registro"], h["estudiante"], h["medico"], h["diagnostico"], h["tratamiento"])
        for h in self.clinico_ctrl.listar_para_vista()
      ],
    )
