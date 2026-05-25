"""Controlador de gestión de usuarios"""
from config.settings import LOG_USUARIOS, ROL_MEDICO
from controllers.base_controller import BaseController
from models import appointment_model, user_model
from security.rbac import Permisos


class UserController(BaseController):
  def puede_gestionar(self) -> bool:
    return Permisos.puede_gestionar_usuarios(self.sesion["rol"])

  def listar_usuarios(self) -> list[dict]:
    usuarios = user_model.listar_todos()
    self._log_consulta("Consulta de usuarios", len(usuarios))
    return usuarios

  def crear_usuario(
    self,
    usuario: str,
    contrasena: str,
    nombre: str,
    rol: str,
    cedula: str,
  ) -> tuple[bool, str]:
    if not self._requiere(self.puede_gestionar(), "Intento no autorizado de crear usuario", f"Usuario: {usuario}"):
      return False, "No tiene permisos para esta acción."
    ok, msg = user_model.crear_usuario(usuario, contrasena, nombre, rol, cedula)
    self._log(
      LOG_USUARIOS,
      "Creación de usuario",
      f"Usuario: {usuario} | Cédula: {cedula.strip()} | Rol: {rol} | {msg}",
      exito=ok,
    )
    return ok, msg

  def guardar_cambios(
    self,
    usuario_id: int,
    usuario: str,
    nombre: str,
    cedula: str,
    rol: str,
    contrasena: str = "",
  ) -> tuple[bool, str]:
    if not self._requiere(self.puede_gestionar(), "Intento no autorizado de modificar usuario", f"ID: {usuario_id}"):
      return False, "No tiene permisos para esta acción."

    anterior = user_model.obtener_por_id(usuario_id)
    if not anterior:
      return False, "Usuario no encontrado."

    ok, msg = user_model.actualizar_usuario(
      usuario_id, usuario, nombre, cedula, rol, contrasena
    )
    detalle = (
      f"ID: {usuario_id} | Usuario: {anterior['usuario']} -> {usuario.strip()} | "
      f"Cédula: {cedula.strip()} | Rol: {anterior['rol']} -> {rol}"
    )
    if ok and anterior["rol"] == ROL_MEDICO and rol != ROL_MEDICO:
      detalle += " | Acceso a historiales revocado."
    self._log(LOG_USUARIOS, "Modificación de usuario", f"{detalle} | {msg}", exito=ok)
    return ok, msg

  def eliminar_usuario(self, usuario_id: int) -> tuple[bool, str]:
    if not self._requiere(self.puede_gestionar(), "Intento no autorizado de eliminar usuario", f"ID: {usuario_id}"):
      return False, "No tiene permisos para esta acción."

    if usuario_id == self.sesion["id"]:
      return False, "No puede eliminar su propia cuenta."

    anterior = user_model.obtener_por_id(usuario_id)
    if not anterior:
      return False, "Usuario no encontrado."

    ok, msg = user_model.eliminar_usuario(usuario_id)
    self._log(
      LOG_USUARIOS,
      "Eliminación de usuario",
      f"ID: {usuario_id} | Usuario: {anterior['usuario']} | Cédula: {anterior.get('cedula', '')} | {msg}",
      exito=ok,
    )
    return ok, msg

  def listar_medicos(self) -> list[dict]:
    return user_model.listar_por_rol("medico")

  def listar_estudiantes(self) -> list[dict]:
    return user_model.listar_por_rol("estudiante")

  def listar_estudiantes_atendidos(self, medico_id: int) -> list[dict]:
    return appointment_model.listar_estudiantes_atendidos_por_medico(medico_id)
