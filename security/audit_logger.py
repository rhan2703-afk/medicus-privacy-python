"""Registro centralizado de acciones del sistema."""
from datetime import datetime
from typing import Optional

from models import log_model


def registrar(
  clasificacion: str,
  accion: str,
  detalle: str = "",
  exito: bool = True,
  sesion: Optional[dict] = None,
  usuario_nombre: str = "sistema",
) -> None:
  usuario_id = None
  rol = "-"
  if sesion:
    usuario_id = sesion.get("id")
    usuario_nombre = sesion.get("nombre", sesion.get("usuario", "desconocido"))
    rol = sesion.get("rol", "-")

  log_model.insertar(
    fecha=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    usuario_id=usuario_id,
    usuario_nombre=usuario_nombre,
    rol=rol,
    clasificacion=clasificacion,
    accion=accion,
    detalle=detalle,
    exito=exito,
  )
