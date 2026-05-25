"""Control de acceso basado en roles (RBAC)."""
from config.settings import (
    ROL_ADMIN,
    ROL_ESTUDIANTE,
    ROL_MEDICO,
    ROL_RECEPCIONISTA,
)


class Permisos:
  """Define qué puede hacer cada rol en el sistema."""

  @staticmethod
  def puede_gestionar_usuarios(rol: str) -> bool:
    return rol == ROL_ADMIN

  @staticmethod
  def puede_agendar_citas(rol: str) -> bool:
    return rol in (ROL_ADMIN, ROL_RECEPCIONISTA)

  @staticmethod
  def puede_cancelar_citas(rol: str) -> bool:
    return rol in (ROL_ADMIN, ROL_RECEPCIONISTA)

  @staticmethod
  def puede_ver_diagnostico(rol: str) -> bool:
    """Solo médico y administrador pueden ver datos clínicos sensibles."""
    return rol in (ROL_ADMIN, ROL_MEDICO)

  @staticmethod
  def puede_registrar_historia(rol: str) -> bool:
    return rol in (ROL_ADMIN, ROL_MEDICO)

  @staticmethod
  def puede_ver_propia_historia(rol: str) -> bool:
    return rol == ROL_ESTUDIANTE

  @staticmethod
  def puede_ver_citas(rol: str) -> bool:
    return rol in (ROL_ADMIN, ROL_MEDICO, ROL_RECEPCIONISTA, ROL_ESTUDIANTE)

  @staticmethod
  def puede_ver_logs(rol: str) -> bool:
    return rol == ROL_ADMIN
