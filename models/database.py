"""Conexión e inicialización de la base de datos SQLite."""
import sqlite3
from pathlib import Path

from config.settings import DB_PATH, KEY_PATH, ROL_ADMIN
from security.encryption import CifradoClinico


def obtener_conexion() -> sqlite3.Connection:
  DB_PATH.parent.mkdir(parents=True, exist_ok=True)
  conexion = sqlite3.connect(DB_PATH)
  conexion.row_factory = sqlite3.Row
  return conexion


def inicializar_bd() -> None:
  """Crea tablas y datos de demostración si la BD está vacía pa no andar valiendo verga."""
  conexion = obtener_conexion()
  cursor = conexion.cursor()

  cursor.executescript(
    """
    CREATE TABLE IF NOT EXISTS usuarios (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      usuario TEXT UNIQUE NOT NULL,
      contrasena TEXT NOT NULL,
      nombre TEXT NOT NULL,
      cedula TEXT UNIQUE NOT NULL,
      rol TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS citas (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      estudiante_id INTEGER NOT NULL,
      medico_id INTEGER NOT NULL,
      fecha TEXT NOT NULL,
      hora TEXT NOT NULL,
      motivo TEXT,
      estado TEXT NOT NULL DEFAULT 'programada',
      FOREIGN KEY (estudiante_id) REFERENCES usuarios(id),
      FOREIGN KEY (medico_id) REFERENCES usuarios(id)
    );

    CREATE TABLE IF NOT EXISTS historias_clinicas (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      estudiante_id INTEGER NOT NULL,
      medico_id INTEGER NOT NULL,
      cita_id INTEGER,
      diagnostico_cifrado TEXT NOT NULL,
      tratamiento_cifrado TEXT NOT NULL,
      fecha_registro TEXT NOT NULL,
      FOREIGN KEY (estudiante_id) REFERENCES usuarios(id),
      FOREIGN KEY (medico_id) REFERENCES usuarios(id),
      FOREIGN KEY (cita_id) REFERENCES citas(id)
    );

    CREATE TABLE IF NOT EXISTS logs_sistema (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      fecha TEXT NOT NULL,
      usuario_id INTEGER,
      usuario_nombre TEXT NOT NULL,
      rol TEXT NOT NULL,
      clasificacion TEXT NOT NULL,
      accion TEXT NOT NULL,
      detalle TEXT,
      exito INTEGER NOT NULL DEFAULT 1
    );
    """
  )

  _migrar_cedula(cursor)
  _asegurar_cita_demo(cursor)

  cursor.execute("SELECT COUNT(*) FROM usuarios")
  if cursor.fetchone()[0] == 0:
    _crear_datos_iniciales(cursor, conexion)

  conexion.commit()
  conexion.close()


def _migrar_cedula(cursor: sqlite3.Cursor) -> None:
  """Añade cédula a bases de datos creadas antes de este campo."""
  cursor.execute("PRAGMA table_info(usuarios)")
  columnas = {fila[1] for fila in cursor.fetchall()}
  if "cedula" in columnas:
    return

  cursor.execute("ALTER TABLE usuarios ADD COLUMN cedula TEXT")
  cursor.execute(
    "CREATE UNIQUE INDEX IF NOT EXISTS idx_usuarios_cedula ON usuarios(cedula)"
  )

  cedulas_demo = {
    "admin": "25760123",
    "recepcion": "25760223",
    "dr.garcia": "25760233",
    "estudiante1": "25760333"
  }
  for usuario, cedula in cedulas_demo.items():
    cursor.execute(
      "UPDATE usuarios SET cedula = ? WHERE usuario = ? AND (cedula IS NULL OR cedula = '')",
      (cedula, usuario),
    )


def _asegurar_cita_demo(cursor: sqlite3.Cursor) -> None:
  """Vincula médico y estudiante de demo para regla de atención previa."""
  cursor.execute(
    """
    SELECT 1 FROM citas
    WHERE medico_id = 3 AND estudiante_id = 4 AND estado != 'cancelada'
    LIMIT 1
    """
  )
  if cursor.fetchone():
    return
  cursor.execute("SELECT id FROM usuarios WHERE id = 3 AND rol = 'medico'")
  if not cursor.fetchone():
    return
  cursor.execute("SELECT id FROM usuarios WHERE id = 4 AND rol = 'estudiante'")
  if not cursor.fetchone():
    return
  cursor.execute(
    """
    INSERT INTO citas (estudiante_id, medico_id, fecha, hora, motivo, estado)
    VALUES (4, 3, date('now'), '09:00', 'Consulta general', 'programada')
    """
  )


def _crear_datos_iniciales(cursor: sqlite3.Cursor, conexion: sqlite3.Connection) -> None:
  """Usuarios de prueba para la universidad."""
  from models.user_model import hash_contrasena
  usuarios = [
    ("admin", "admin123", "Administrador Sistema", "10000001", ROL_ADMIN),
    ("recepcion", "recep123", "Ana Recepcionista", "10000002", "recepcionista"),
    ("dr.garcia", "medico123", "Carlos García", "10000003", "medico"),
    ("estudiante1", "est123", "María López", "10000004", "estudiante"),
  ]
  for usuario, contrasena, nombre, cedula, rol in usuarios:
    cursor.execute(
      "INSERT INTO usuarios (usuario, contrasena, nombre, cedula, rol) VALUES (?, ?, ?, ?, ?)",
      (usuario, hash_contrasena(contrasena), nombre, cedula, rol),
    )

  # Cita de atención previa (requerida para acceso al expediente)
  cursor.execute(
    """
    INSERT INTO citas (estudiante_id, medico_id, fecha, hora, motivo, estado)
    VALUES (4, 3, date('now'), '09:00', 'Consulta general', 'programada')
    """
  )

  # Historia clínica de ejemplo (campos cifrados en BD)
  cifrado = CifradoClinico(KEY_PATH)
  cursor.execute(
    """
    INSERT INTO historias_clinicas
      (estudiante_id, medico_id, cita_id, diagnostico_cifrado, tratamiento_cifrado, fecha_registro)
    VALUES (?, ?, NULL, ?, ?, datetime('now','localtime'))
    """,
    (
      4,
      3,
      cifrado.cifrar("Rinitis alérgica estacional"),
      cifrado.cifrar("Antihistamínico oral por 7 días, evitar alérgenos"),
    ),
  )
  conexion.commit()
