"""Modelo de acceso a datos de usuarios."""
import hashlib
from typing import Optional

from config.settings import ROLES_VALIDOS
from models.database import obtener_conexion
from security.validators import validar_cedula, validar_nombre

MSG_YA_REGISTRADO = "Ese usuario ya se encuentra registrado."


def hash_contrasena(contrasena: str) -> str:
  return hashlib.sha256(contrasena.encode("utf-8")).hexdigest()


def _columnas_usuario() -> str:
  return "id, usuario, nombre, cedula, rol"


def _existe(campo: str, valor: str, excluir_id: int | None = None) -> bool:
  conexion = obtener_conexion()
  sql = f"SELECT 1 FROM usuarios WHERE {campo} = ?"
  params: list = [valor]
  if excluir_id is not None:
    sql += " AND id != ?"
    params.append(excluir_id)
  existe = conexion.execute(sql, params).fetchone() is not None
  conexion.close()
  return existe


def autenticar(usuario: str, contrasena: str) -> Optional[dict]:
  conexion = obtener_conexion()
  fila = conexion.execute(
    "SELECT * FROM usuarios WHERE usuario = ? AND contrasena = ?",
    (usuario, hash_contrasena(contrasena)),
  ).fetchone()
  conexion.close()
  return dict(fila) if fila else None


def listar_por_rol(rol: str) -> list[dict]:
  conexion = obtener_conexion()
  filas = conexion.execute(
    f"SELECT {_columnas_usuario()} FROM usuarios WHERE rol = ? ORDER BY nombre",
    (rol,),
  ).fetchall()
  conexion.close()
  return [dict(f) for f in filas]


def listar_todos() -> list[dict]:
  conexion = obtener_conexion()
  filas = conexion.execute(
    f"SELECT {_columnas_usuario()} FROM usuarios ORDER BY rol, nombre"
  ).fetchall()
  conexion.close()
  return [dict(f) for f in filas]


def obtener_por_id(usuario_id: int) -> Optional[dict]:
  conexion = obtener_conexion()
  fila = conexion.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
  conexion.close()
  return dict(fila) if fila else None


def crear_usuario(
  usuario: str,
  contrasena: str,
  nombre: str,
  rol: str,
  cedula: str,
) -> tuple[bool, str]:
  usuario = usuario.strip()

  if rol not in ROLES_VALIDOS:
    return False, f"Rol inválido. Use: {', '.join(ROLES_VALIDOS)}"
  if not usuario:
    return False, "El usuario (login) es obligatorio."
  if not contrasena:
    return False, "La contraseña es obligatoria."

  ok_nom, nombre_o_error = validar_nombre(nombre)
  if not ok_nom:
    return False, nombre_o_error

  ok_ced, cedula_o_error = validar_cedula(cedula)
  if not ok_ced:
    return False, cedula_o_error

  if _existe("usuario", usuario) or _existe("cedula", cedula_o_error):
    return False, MSG_YA_REGISTRADO

  conexion = obtener_conexion()
  conexion.execute(
    "INSERT INTO usuarios (usuario, contrasena, nombre, cedula, rol) VALUES (?, ?, ?, ?, ?)",
    (usuario, hash_contrasena(contrasena), nombre_o_error, cedula_o_error, rol),
  )
  conexion.commit()
  conexion.close()
  return True, "Usuario creado correctamente."


def actualizar_usuario(
  usuario_id: int,
  usuario: str,
  nombre: str,
  cedula: str,
  rol: str,
  contrasena: str = "",
) -> tuple[bool, str]:
  actual = obtener_por_id(usuario_id)
  if not actual:
    return False, "Usuario no encontrado."

  usuario = usuario.strip()
  if rol not in ROLES_VALIDOS:
    return False, f"Rol inválido. Use: {', '.join(ROLES_VALIDOS)}"
  if not usuario:
    return False, "El usuario (login) es obligatorio."

  ok_nom, nombre_ok = validar_nombre(nombre)
  if not ok_nom:
    return False, nombre_ok

  ok_ced, cedula_ok = validar_cedula(cedula)
  if not ok_ced:
    return False, cedula_ok

  if _existe("usuario", usuario, excluir_id=usuario_id):
    return False, MSG_YA_REGISTRADO
  if _existe("cedula", cedula_ok, excluir_id=usuario_id):
    return False, MSG_YA_REGISTRADO

  conexion = obtener_conexion()
  if contrasena:
    conexion.execute(
      """
      UPDATE usuarios
      SET usuario = ?, nombre = ?, cedula = ?, rol = ?, contrasena = ?
      WHERE id = ?
      """,
      (usuario, nombre_ok, cedula_ok, rol, hash_contrasena(contrasena), usuario_id),
    )
  else:
    conexion.execute(
      "UPDATE usuarios SET usuario = ?, nombre = ?, cedula = ?, rol = ? WHERE id = ?",
      (usuario, nombre_ok, cedula_ok, rol, usuario_id),
    )
  conexion.commit()
  conexion.close()
  return True, "Cambios guardados correctamente."


def eliminar_usuario(usuario_id: int) -> tuple[bool, str]:
  actual = obtener_por_id(usuario_id)
  if not actual:
    return False, "Usuario no encontrado."

  conexion = obtener_conexion()
  conexion.execute(
    "DELETE FROM citas WHERE estudiante_id = ? OR medico_id = ?",
    (usuario_id, usuario_id),
  )
  conexion.execute(
    "DELETE FROM historias_clinicas WHERE estudiante_id = ? OR medico_id = ?",
    (usuario_id, usuario_id),
  )
  conexion.execute("DELETE FROM usuarios WHERE id = ?", (usuario_id,))
  conexion.commit()
  conexion.close()
  return True, f"Usuario '{actual['usuario']}' eliminado."
