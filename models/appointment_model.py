"""Modelo de acceso a datos de citas médicas."""
from models.database import obtener_conexion


def crear_cita(estudiante_id: int, medico_id: int, fecha: str, hora: str, motivo: str) -> int:
  conexion = obtener_conexion()
  cursor = conexion.execute(
    """
    INSERT INTO citas (estudiante_id, medico_id, fecha, hora, motivo, estado)
    VALUES (?, ?, ?, ?, ?, 'programada')
    """,
    (estudiante_id, medico_id, fecha, hora, motivo),
  )
  cita_id = cursor.lastrowid
  conexion.commit()
  conexion.close()
  return cita_id


def cancelar_cita(cita_id: int) -> None:
  conexion = obtener_conexion()
  conexion.execute(
    "UPDATE citas SET estado = 'cancelada' WHERE id = ?",
    (cita_id,),
  )
  conexion.commit()
  conexion.close()


def listar_citas(incluir_canceladas: bool = False) -> list[dict]:
  conexion = obtener_conexion()
  sql = """
    SELECT c.id, c.fecha, c.hora, c.motivo, c.estado,
           e.nombre AS estudiante, m.nombre AS medico,
           c.estudiante_id, c.medico_id
    FROM citas c
    JOIN usuarios e ON c.estudiante_id = e.id
    JOIN usuarios m ON c.medico_id = m.id
  """
  if not incluir_canceladas:
    sql += " WHERE c.estado != 'cancelada'"
  sql += " ORDER BY c.fecha DESC, c.hora DESC"
  filas = conexion.execute(sql).fetchall()
  conexion.close()
  return [dict(f) for f in filas]


def listar_citas_estudiante(estudiante_id: int) -> list[dict]:
  conexion = obtener_conexion()
  filas = conexion.execute(
    """
    SELECT c.id, c.fecha, c.hora, c.motivo, c.estado, m.nombre AS medico
    FROM citas c
    JOIN usuarios m ON c.medico_id = m.id
    WHERE c.estudiante_id = ? AND c.estado != 'cancelada'
    ORDER BY c.fecha DESC, c.hora DESC
    """,
    (estudiante_id,),
  ).fetchall()
  conexion.close()
  return [dict(f) for f in filas]


def medico_ha_atendido_estudiante(medico_id: int, estudiante_id: int) -> bool:
  """True si el médico tiene cita activa o historia clínica con ese estudiante."""
  conexion = obtener_conexion()
  fila = conexion.execute(
    """
    SELECT 1 FROM citas
    WHERE medico_id = ? AND estudiante_id = ? AND estado != 'cancelada'
    LIMIT 1
    """,
    (medico_id, estudiante_id),
  ).fetchone()
  if fila:
    conexion.close()
    return True
  fila = conexion.execute(
    """
    SELECT 1 FROM historias_clinicas
    WHERE medico_id = ? AND estudiante_id = ?
    LIMIT 1
    """,
    (medico_id, estudiante_id),
  ).fetchone()
  conexion.close()
  return fila is not None


def listar_estudiantes_atendidos_por_medico(medico_id: int) -> list[dict]:
  conexion = obtener_conexion()
  filas = conexion.execute(
    """
    SELECT DISTINCT u.id, u.nombre
    FROM usuarios u
    WHERE u.rol = 'estudiante'
      AND u.id IN (
        SELECT estudiante_id FROM citas
        WHERE medico_id = ? AND estado != 'cancelada'
        UNION
        SELECT estudiante_id FROM historias_clinicas WHERE medico_id = ?
      )
    ORDER BY u.nombre
    """,
    (medico_id, medico_id),
  ).fetchall()
  conexion.close()
  return [dict(f) for f in filas]


def listar_citas_medico(medico_id: int) -> list[dict]:
  conexion = obtener_conexion()
  filas = conexion.execute(
    """
    SELECT c.id, c.fecha, c.hora, c.motivo, c.estado, e.nombre AS estudiante, c.estudiante_id
    FROM citas c
    JOIN usuarios e ON c.estudiante_id = e.id
    WHERE c.medico_id = ? AND c.estado != 'cancelada'
    ORDER BY c.fecha DESC, c.hora DESC
    """,
    (medico_id,),
  ).fetchall()
  conexion.close()
  return [dict(f) for f in filas]
