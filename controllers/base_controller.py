"""Funciones comunes para todos los controladores."""
from collections.abc import Callable

from config.settings import LOG_CONSULTA, LOG_SEGURIDAD
from models import user_model
from security.audit_logger import registrar


class BaseController:
  def __init__(self, sesion: dict):
    self.sesion = sesion

  def rol_actual(self) -> str:
    """Rol vigente en BD (refleja cambios del administrador)."""
    usuario = user_model.obtener_por_id(self.sesion["id"])
    return usuario["rol"] if usuario else self.sesion["rol"]

  def _denegar(self, accion: str, detalle: str = "") -> tuple[bool, str]:
    registrar(LOG_SEGURIDAD, accion, detalle, exito=False, sesion=self.sesion)
    return False, "No tiene permisos para esta acción."

  def _requiere(self, permitido: bool, accion: str, detalle: str = "") -> bool:
    if not permitido:
      self._denegar(accion, detalle)
    return permitido

  def _log(self, clasificacion: str, accion: str, detalle: str, exito: bool = True) -> None:
    registrar(clasificacion, accion, detalle, exito=exito, sesion=self.sesion)

  def _log_consulta(self, accion: str, cantidad: int, extra: str = "") -> None:
    detalle = f"Registros: {cantidad}"
    if extra:
      detalle = f"{extra} | {detalle}"
    self._log(LOG_CONSULTA, accion, detalle)

  def _nombre_usuario(self, usuario_id: int) -> str:
    u = user_model.obtener_por_id(usuario_id)
    return u["nombre"] if u else str(usuario_id)
