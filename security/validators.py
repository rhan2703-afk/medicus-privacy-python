"""Validaciones reutilizables del sistema."""
import re
from datetime import datetime

CEDULA_MAX_DIGITOS = 8
PATRON_NOMBRE = re.compile(r"^[a-zA-ZáéíóúÁÉÍÓÚñÑüÜ\s]+$")


def validar_cedula(cedula: str) -> tuple[bool, str]:
  """
  Valida formato de cédula.
  Retorna (True, cédula_normalizada) o (False, mensaje_error).
  """
  cedula = cedula.strip()
  if not cedula:
    return False, "La cédula es obligatoria."
  if not cedula.isdigit():
    return False, f"La cédula solo puede contener dígitos (máximo {CEDULA_MAX_DIGITOS})."
  if len(cedula) > CEDULA_MAX_DIGITOS:
    return False, f"La cédula debe tener máximo {CEDULA_MAX_DIGITOS} dígitos."
  return True, cedula


def validar_nombre(nombre: str) -> tuple[bool, str]:
  """Solo letras y espacios (incluye tildes y ñ)."""
  nombre = nombre.strip()
  if not nombre:
    return False, "El nombre es obligatorio."
  if not PATRON_NOMBRE.match(nombre):
    return False, "El nombre solo puede contener letras y espacios."
  return True, nombre


def validar_fecha_cita(fecha: str) -> tuple[bool, str]:
  """Formato AAAA-MM-DD y fecha calendario válida."""
  fecha = fecha.strip()
  if not fecha:
    return False, "La fecha es obligatoria."
  if not re.match(r"^\d{4}-\d{2}-\d{2}$", fecha):
    return False, "Fecha inválida. Use AAAA-MM-DD (ej: 2026-05-20)."
  try:
    datetime.strptime(fecha, "%Y-%m-%d")
  except ValueError:
    return False, "Fecha inválida. Verifique día y mes."
  return True, fecha


def validar_hora_cita(hora: str) -> tuple[bool, str]:
  """Formato HH:MM (00:00 a 23:59)."""
  hora = hora.strip()
  if not hora:
    return False, "La hora es obligatoria."
  if not re.match(r"^\d{2}:\d{2}$", hora):
    return False, "Hora inválida. Use HH:MM (ej: 09:30)."
  try:
    datetime.strptime(hora, "%H:%M")
  except ValueError:
    return False, "Hora inválida. Use valores entre 00:00 y 23:59."
  return True, hora
