"""Cifrado simétrico de campos sensibles (diagnóstico y tratamiento)."""
from pathlib import Path

from cryptography.fernet import Fernet


class CifradoClinico:
  """Gestiona la llave y el cifrado/descifrado de textos clínicos."""

  def __init__(self, ruta_llave: Path):
    self.ruta_llave = ruta_llave
    self._fernet = self._cargar_o_crear_llave()

  def _cargar_o_crear_llave(self) -> Fernet:
    self.ruta_llave.parent.mkdir(parents=True, exist_ok=True)
    if self.ruta_llave.exists():
      llave = self.ruta_llave.read_bytes()
    else:
      llave = Fernet.generate_key()
      self.ruta_llave.write_bytes(llave)
    return Fernet(llave)

  def cifrar(self, texto: str) -> str:
    if not texto:
      return ""
    return self._fernet.encrypt(texto.encode("utf-8")).decode("utf-8")

  def descifrar(self, texto_cifrado: str) -> str:
    if not texto_cifrado:
      return ""
    return self._fernet.decrypt(texto_cifrado.encode("utf-8")).decode("utf-8")
