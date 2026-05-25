"""Panel del recepcionista - citas sin ver diagnóstico."""
import tkinter as tk
from tkinter import ttk

from controllers.appointment_controller import AppointmentController
from controllers.clinical_controller import ClinicalController
from controllers.user_controller import UserController
from views.components import (
  crear_entrada_fecha,
  crear_entrada_hora,
  crear_tabla,
  ejecutar_accion,
  id_desde_combo,
  llenar_tabla,
  mostrar_error,
  opciones_combo,
  titulo,
)


class ReceptionistPanel(ttk.Frame):
  def __init__(self, parent, sesion: dict):
    super().__init__(parent, padding=10)
    self.citas_ctrl = AppointmentController(sesion)
    self.clinico_ctrl = ClinicalController(sesion)
    self.user_ctrl = UserController(sesion)
    self._construir()

  def _construir(self) -> None:
    titulo(self, "Recepción: agendar y cancelar citas", "Sin acceso a diagnósticos ni tratamientos.")

    marco_cita = ttk.LabelFrame(self, text="Agendar cita", padding=10)
    marco_cita.pack(fill=tk.X, pady=8)

    self.combo_estudiante = ttk.Combobox(marco_cita, width=30, state="readonly")
    self.combo_medico = ttk.Combobox(marco_cita, width=30, state="readonly")
    for texto, widget in [("Estudiante:", self.combo_estudiante), ("Médico:", self.combo_medico)]:
      fila = ttk.Frame(marco_cita)
      fila.pack(fill=tk.X, pady=2)
      ttk.Label(fila, text=texto, width=12).pack(side=tk.LEFT)
      widget.pack(side=tk.LEFT, padx=5)

    fila_fecha = ttk.Frame(marco_cita)
    fila_fecha.pack(fill=tk.X, pady=2)
    ttk.Label(fila_fecha, text="Fecha (AAAA-MM-DD):", width=20).pack(side=tk.LEFT)
    self.entry_fecha = crear_entrada_fecha(fila_fecha)
    self.entry_fecha.pack(side=tk.LEFT, padx=5)
    ttk.Label(fila_fecha, text="Hora (HH:MM):").pack(side=tk.LEFT)
    self.entry_hora = crear_entrada_hora(fila_fecha)
    self.entry_hora.pack(side=tk.LEFT, padx=5)

    fila_motivo = ttk.Frame(marco_cita)
    fila_motivo.pack(fill=tk.X, pady=2)
    ttk.Label(fila_motivo, text="Motivo:", width=12).pack(side=tk.LEFT)
    self.entry_motivo = ttk.Entry(fila_motivo, width=40)
    self.entry_motivo.pack(side=tk.LEFT, padx=5)

    ttk.Button(marco_cita, text="Agendar cita", command=self._agendar).pack(pady=5)
    ttk.Button(marco_cita, text="Cancelar cita seleccionada", command=self._cancelar).pack(pady=2)

    marco_lista = ttk.LabelFrame(self, text="Citas programadas", padding=8)
    marco_lista.pack(fill=tk.BOTH, expand=True, pady=5)
    self.tabla_citas = crear_tabla(
      marco_lista, ["ID", "Fecha", "Hora", "Estudiante", "Médico", "Motivo", "Estado"], 6
    )

    marco_hist = ttk.LabelFrame(self, text="Historias clínicas (vista restringida)", padding=8)
    marco_hist.pack(fill=tk.BOTH, expand=True, pady=5)
    self.tabla_hist = crear_tabla(
      marco_hist, ["ID", "Fecha", "Estudiante", "Médico", "Diagnóstico", "Tratamiento"], 4
    )

    self._cargar_combos()
    self.actualizar()

  def _cargar_combos(self) -> None:
    estudiantes = self.user_ctrl.listar_estudiantes()
    medicos = self.user_ctrl.listar_medicos()
    self.combo_estudiante["values"] = opciones_combo(estudiantes)
    self.combo_medico["values"] = opciones_combo(medicos)
    if estudiantes:
      self.combo_estudiante.current(0)
    if medicos:
      self.combo_medico.current(0)

  def _agendar(self) -> None:
    ok, msg = self.citas_ctrl.agendar(
      id_desde_combo(self.combo_estudiante),
      id_desde_combo(self.combo_medico),
      self.entry_fecha.get().strip(),
      self.entry_hora.get().strip(),
      self.entry_motivo.get().strip(),
    )
    ejecutar_accion(ok, msg, self.actualizar)

  def _cancelar(self) -> None:
    sel = self.tabla_citas.selection()
    if not sel:
      mostrar_error("Seleccione una cita.")
      return
    cita_id = int(self.tabla_citas.item(sel[0], "values")[0])
    ejecutar_accion(*self.citas_ctrl.cancelar(cita_id), self.actualizar)

  def actualizar(self) -> None:
    llenar_tabla(
      self.tabla_citas,
      [
        (c["id"], c["fecha"], c["hora"], c.get("estudiante", "-"), c.get("medico", "-"), c.get("motivo", ""), c["estado"])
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
