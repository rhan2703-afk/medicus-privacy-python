"""Controlador de historias clínicas cifradas"""
from config.settings import LOG_HISTORIAS, LOG_SEGURIDAD, ROL_ADMIN, ROL_MEDICO
from controllers.base_controller import BaseController
from models import appointment_model, clinical_model, user_model
from security.rbac import Permisos


class ClinicalController(BaseController):
  def registrar(self, estudiante_id: int, diagnostico: str, tratamiento: str, cita_id: int | None = None) -> tuple[bool, str]:
    rol = self.rol_actual()
    if not self._requiere(
      Permisos.puede_registrar_historia(rol),
      "Intento no autorizado de registrar historia clínica",
    ):
      return False, "Solo el personal médico autorizado puede registrar historias."

    if not diagnostico or not tratamiento:
      return False, "Diagnóstico y tratamiento son obligatorios."

    medico_id = self._obtener_medico_registro(rol)
    if medico_id is None:
      return False, "No hay médicos registrados."

    if rol == ROL_MEDICO and not appointment_model.medico_ha_atendido_estudiante(medico_id, estudiante_id):
      self._log(
        LOG_SEGURIDAD,
        "Registro de historia denegado: sin atención previa",
        f"Estudiante: {self._nombre_usuario(estudiante_id)}",
        exito=False,
      )
      return False, (
        "No puede registrar historias de un estudiante que no ha atendido. "
        "Primero debe existir una cita con ese paciente."
      )

    historia_id = clinical_model.registrar_historia(
      estudiante_id, medico_id, diagnostico, tratamiento, cita_id
    )
    self._log(
      LOG_HISTORIAS,
      "Historia clínica registrada",
      f"ID: {historia_id} | Estudiante: {self._nombre_usuario(estudiante_id)}",
    )
    return True, "Historia clínica registrada y cifrada en la base de datos."

  def listar_para_vista(self) -> list[dict]:
    rol = self.rol_actual()

    if rol == "estudiante":
      historias = clinical_model.listar_historias_estudiante(self.sesion["id"])
      self._log_consulta("Consulta de historia clínica propia", len(historias))
      return historias

    if rol == ROL_MEDICO:
      historias = clinical_model.listar_historias_medico(self.sesion["id"])
      self._log_consulta("Consulta de expedientes (médico)", len(historias))
      return historias

    if self.sesion.get("rol") == ROL_MEDICO:
      self._log(
        LOG_SEGURIDAD,
        "Acceso a historiales denegado por cambio de rol",
        f"Rol en sesión: medico | Rol actual: {rol}",
        exito=False,
      )
      return []

    descifrar = Permisos.puede_ver_diagnostico(rol)
    historias = clinical_model.listar_historias(descifrar=descifrar)
    self._log_consulta(
      "Consulta de historias clínicas",
      len(historias),
      f"Rol: {rol} | Descifrado: {descifrar}",
    )
    return historias

  def listar_estudiantes_para_registro(self) -> list[dict]:
    if self.rol_actual() == ROL_MEDICO:
      return appointment_model.listar_estudiantes_atendidos_por_medico(self.sesion["id"])
    return user_model.listar_por_rol("estudiante")

  def _obtener_medico_registro(self, rol: str) -> int | None:
    if rol == ROL_MEDICO:
      return self.sesion["id"]
    if rol == ROL_ADMIN:
      medicos = user_model.listar_por_rol("medico")
      return medicos[0]["id"] if medicos else None
    return None
