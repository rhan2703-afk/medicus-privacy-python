"""Modelo de historias clínicas con campos cifrados en BD."""
from datetime import datetime

from config.settings import KEY_PATH
from models.database import obtener_conexion
from security.encryption import CifradoClinico

_cifrado = CifradoClinico(KEY_PATH)
_TEXTO_BLOQUEADO = "[DATOS CIFRADOS - Acceso restringido]"

_SQL_HISTORIAS = """
  SELECT h.id, h.fecha_registro, h.cita_id,
         e.nombre AS estudiante, m.nombre AS medico,
         h.estudiante_id, h.medico_id,
         h.diagnostico_cifrado, h.tratamiento_cifrado
  FROM historias_clinicas h
  JOIN usuarios e ON h.estudiante_id = e.id
  JOIN usuarios m ON h.medico_id = m.id
"""


def registrar_historia(
  estudiante_id: int,
  medico_id: int,
  diagnostico: str,
  tratamiento: str,
  cita_id: int | None = None,
) -> int:
  conexion = obtener_conexion()
  cursor = conexion.execute(
    """
    INSERT INTO historias_clinicas
      (estudiante_id, medico_id, cita_id, diagnostico_cifrado, tratamiento_cifrado, fecha_registro)
    VALUES (?, ?, ?, ?, ?, ?)
    """,
    (
      estudiante_id,
      medico_id,
      cita_id,
      _cifrado.cifrar(diagnostico),
      _cifrado.cifrar(tratamiento),
      datetime.now().strftime("%Y-%m-%d %H:%M"),
    ),
  )
  historia_id = cursor.lastrowid
  conexion.commit()
  conexion.close()
  return historia_id


def listar_historias(descifrar: bool = False, estudiante_ids: list[int] | None = None) -> list[dict]:
  sql = _SQL_HISTORIAS
  params: tuple = ()
  if estudiante_ids is not None:
    if not estudiante_ids:
      return []
    marcadores = ",".join("?" * len(estudiante_ids))
    sql += f" WHERE h.estudiante_id IN ({marcadores})"
    params = tuple(estudiante_ids)
  sql += " ORDER BY h.fecha_registro DESC"

  conexion = obtener_conexion()
  filas = conexion.execute(sql, params).fetchall()
  conexion.close()
  return _mapear_filas(filas, descifrar)


def listar_historias_medico(medico_id: int, descifrar: bool = True) -> list[dict]:
  from models import appointment_model

  estudiantes = appointment_model.listar_estudiantes_atendidos_por_medico(medico_id)
  return listar_historias(descifrar=descifrar, estudiante_ids=[e["id"] for e in estudiantes])


def listar_historias_estudiante(estudiante_id: int) -> list[dict]:
  conexion = obtener_conexion()
  filas = conexion.execute(
    """
    SELECT h.id, h.fecha_registro, m.nombre AS medico,
           h.diagnostico_cifrado, h.tratamiento_cifrado
    FROM historias_clinicas h
    JOIN usuarios m ON h.medico_id = m.id
    WHERE h.estudiante_id = ?
    ORDER BY h.fecha_registro DESC
    """,
    (estudiante_id,),
  ).fetchall()
  conexion.close()

  return [
    {
      "id": f["id"],
      "fecha_registro": f["fecha_registro"],
      "medico": f["medico"],
      "diagnostico": _cifrado.descifrar(f["diagnostico_cifrado"]),
      "tratamiento": _cifrado.descifrar(f["tratamiento_cifrado"]),
    }
    for f in filas
  ]


def _mapear_filas(filas, descifrar: bool) -> list[dict]:
  resultado = []
  for fila in filas:
    item = {
      "id": fila["id"],
      "fecha_registro": fila["fecha_registro"],
      "estudiante": fila["estudiante"],
      "medico": fila["medico"],
      "estudiante_id": fila["estudiante_id"],
      "medico_id": fila["medico_id"],
      "cita_id": fila["cita_id"],
    }
    if descifrar:
      item["diagnostico"] = _cifrado.descifrar(fila["diagnostico_cifrado"])
      item["tratamiento"] = _cifrado.descifrar(fila["tratamiento_cifrado"])
    else:
      item["diagnostico"] = _TEXTO_BLOQUEADO
      item["tratamiento"] = _TEXTO_BLOQUEADO
    resultado.append(item)
  return resultado
