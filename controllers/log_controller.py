"""Controlador de consulta de logs (administrador)."""
from config.settings import LOG_CLASIFICACIONES, LOG_CONSULTA
from controllers.base_controller import BaseController
from models import log_model
from security.rbac import Permisos


class LogController(BaseController):
  def listar(self, clasificacion: str | None = None) -> list[dict]:
    if not Permisos.puede_ver_logs(self.sesion["rol"]):
      return []

    filtro = clasificacion if clasificacion and clasificacion != "todas" else None
    logs = log_model.listar(filtro)
    self._log_consulta(
      "Consulta de logs del sistema",
      len(logs),
      f"Filtro: {clasificacion or 'todas'}",
    )
    return logs

  @staticmethod
  def clasificaciones_disponibles() -> tuple[str, ...]:
    return ("todas",) + LOG_CLASIFICACIONES
