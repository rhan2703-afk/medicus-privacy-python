"""Controlador de autenticación."""
from config.settings import LOG_AUTENTICACION, LOG_SEGURIDAD
from models import user_model
from security.audit_logger import registrar


class AuthController:
  def iniciar_sesion(self, usuario: str, contrasena: str) -> tuple[bool, str, dict | None]:
    if not usuario or not contrasena:
      registrar(
        LOG_SEGURIDAD,
        "Intento de inicio de sesión incompleto",
        f"Usuario: {usuario or '(vacío)'}",
        exito=False,
        usuario_nombre=usuario or "anónimo",
      )
      return False, "Ingrese usuario y contraseña.", None

    sesion = user_model.autenticar(usuario.strip(), contrasena)
    if sesion:
      registrar(
        LOG_AUTENTICACION,
        "Inicio de sesión exitoso",
        f"Usuario: {sesion['usuario']}",
        sesion=sesion,
      )
      return True, f"Bienvenido, {sesion['nombre']}", sesion

    registrar(
      LOG_SEGURIDAD,
      "Inicio de sesión fallido",
      f"Usuario: {usuario.strip()}",
      exito=False,
      usuario_nombre=usuario.strip(),
    )
    return False, "Usuario o contraseña incorrectos.", None

  @staticmethod
  def cerrar_sesion(sesion: dict) -> None:
    registrar(
      LOG_AUTENTICACION,
      "Cierre de sesión",
      f"Usuario: {sesion.get('usuario', '')}",
      sesion=sesion,
    )
