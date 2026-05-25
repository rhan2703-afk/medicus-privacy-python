"""Panel del estudiante: citas e historias propias."""
import tkinter as tk
from tkinter import ttk

from controllers.appointment_controller import AppointmentController
from controllers.clinical_controller import ClinicalController
from views.components import crear_tabla, llenar_tabla, titulo


class StudentPanel(ttk.Frame):
  def __init__(self, parent, sesion: dict):
    super().__init__(parent, padding=10)
    self.citas_ctrl = AppointmentController(sesion)
    self.clinico_ctrl = ClinicalController(sesion)
    self._construir()

  def _construir(self) -> None:
    titulo(self, "Mis citas médicas")

    marco_citas = ttk.LabelFrame(self, text="Citas", padding=8)
    marco_citas.pack(fill=tk.BOTH, expand=True, pady=8)
    self.tabla_citas = crear_tabla(marco_citas, ["ID", "Fecha", "Hora", "Médico", "Motivo", "Estado"], 6)

    marco_hist = ttk.LabelFrame(self, text="Mi historia clínica", padding=8)
    marco_hist.pack(fill=tk.BOTH, expand=True, pady=8)
    self.tabla_hist = crear_tabla(marco_hist, ["ID", "Fecha", "Médico", "Diagnóstico", "Tratamiento"], 6)

    self.actualizar()

  def actualizar(self) -> None:
    llenar_tabla(
      self.tabla_citas,
      [
        (c["id"], c["fecha"], c["hora"], c["medico"], c.get("motivo", ""), c["estado"])
        for c in self.citas_ctrl.listar_para_vista()
      ],
    )
    llenar_tabla(
      self.tabla_hist,
      [
        (h["id"], h["fecha_registro"], h["medico"], h["diagnostico"], h["tratamiento"])
        for h in self.clinico_ctrl.listar_para_vista()
      ],
    )
