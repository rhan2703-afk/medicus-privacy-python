"""Configuración general del sistema Privacy Medicus."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "medicus.db"
KEY_PATH = DATA_DIR / "clave_cifrado.key"

# Roles del sistema (RBAC)
ROL_ADMIN = "administrador"
ROL_MEDICO = "medico"
ROL_ESTUDIANTE = "estudiante"
ROL_RECEPCIONISTA = "recepcionista"

ROLES_VALIDOS = (ROL_ADMIN, ROL_MEDICO, ROL_ESTUDIANTE, ROL_RECEPCIONISTA)

# Clasificaciones de logs del sistema
LOG_AUTENTICACION = "autenticacion"
LOG_SEGURIDAD = "seguridad"
LOG_USUARIOS = "usuarios"
LOG_CITAS = "citas"
LOG_HISTORIAS = "historias_clinicas"
LOG_CONSULTA = "consulta"
LOG_SISTEMA = "sistema"

LOG_CLASIFICACIONES = (
  LOG_AUTENTICACION,
  LOG_SEGURIDAD,
  LOG_USUARIOS,
  LOG_CITAS,
  LOG_HISTORIAS,
  LOG_CONSULTA,
  LOG_SISTEMA,
)
