"""Controlador de citas médicas"""
from config.settings import LOG_CITAS
from controllers.base_controller import BaseController
from models import appointment_model
from security.rbac import Permisos
from security.validators import validar_fecha_cita, validar_hora_cita


class AppointmentController(BaseController):
  def agendar(self, estudiante_id: int, medico_id: int, fecha: str, hora: str, motivo: str) -> tuple[bool, str]:
    if not self._requiere(
      Permisos.puede_agendar_citas(self.sesion["rol"]),
      "Intento no autorizado de agendar cita",
    ):
      return False, "Su rol no puede agendar citas."
    ok_fecha, fecha_o_error = validar_fecha_cita(fecha)
    if not ok_fecha:
      return False, fecha_o_error
    ok_hora, hora_o_error = validar_hora_cita(hora)
    if not ok_hora:
      return False, hora_o_error

    cita_id = appointment_model.crear_cita(
      estudiante_id, medico_id, fecha_o_error, hora_o_error, motivo
    )
    self._log(
      LOG_CITAS,
      "Cita agendada",
      f"ID: {cita_id} | Estudiante: {self._nombre_usuario(estudiante_id)} | "
      f"Médico: {self._nombre_usuario(medico_id)} | {fecha_o_error} {hora_o_error}",
    )
    return True, "Cita agendada correctamente."

  def cancelar(self, cita_id: int) -> tuple[bool, str]:
    if not self._requiere(
      Permisos.puede_cancelar_citas(self.sesion["rol"]),
      "Intento no autorizado de cancelar cita",
      f"Cita ID: {cita_id}",
    ):
      return False, "Su rol no puede cancelar citas."
    appointment_model.cancelar_cita(cita_id)
    self._log(LOG_CITAS, "Cita cancelada", f"Cita ID: {cita_id}")
    return True, "Cita cancelada."

  def listar_para_vista(self) -> list[dict]:
    rol = self.sesion["rol"]
    if rol == "estudiante":
      citas = appointment_model.listar_citas_estudiante(self.sesion["id"])
    elif rol == "medico":
      citas = appointment_model.listar_citas_medico(self.sesion["id"])
    else:
      citas = appointment_model.listar_citas()
    self._log_consulta("Consulta de citas", len(citas), f"Rol: {rol}")
    return citas
