"""Modelo de logs de auditoría del sistema."""
from models.database import obtener_conexion


def insertar(
  fecha: str,
  usuario_id: int | None,
  usuario_nombre: str,
  rol: str,
  clasificacion: str,
  accion: str,
  detalle: str,
  exito: bool,
) -> None:
  conexion = obtener_conexion()
  conexion.execute(
    """
    INSERT INTO logs_sistema
      (fecha, usuario_id, usuario_nombre, rol, clasificacion, accion, detalle, exito)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """,
    (fecha, usuario_id, usuario_nombre, rol, clasificacion, accion, detalle, 1 if exito else 0),
  )
  conexion.commit()
  conexion.close()


def listar(clasificacion: str | None = None, limite: int = 500) -> list[dict]:
  conexion = obtener_conexion()
  if clasificacion and clasificacion != "todas":
    filas = conexion.execute(
      """
      SELECT id, fecha, usuario_nombre, rol, clasificacion, accion, detalle, exito
      FROM logs_sistema
      WHERE clasificacion = ?
      ORDER BY id DESC
      LIMIT ?
      """,
      (clasificacion, limite),
    ).fetchall()
  else:
    filas = conexion.execute(
      """
      SELECT id, fecha, usuario_nombre, rol, clasificacion, accion, detalle, exito
      FROM logs_sistema
      ORDER BY id DESC
      LIMIT ?
      """,
      (limite,),
    ).fetchall()
  conexion.close()
  return [
    {
      **dict(f),
      "exito": "Sí" if f["exito"] else "No",
    }
    for f in filas
  ]
