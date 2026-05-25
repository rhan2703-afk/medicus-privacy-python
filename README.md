Privacy Medicus

Sistema de gestión de citas médicas con control de acceso por roles y cifrado de historias clínicas.  
Desarrollado en Python con arquitectura MVC e interfaz gráfica Tkinter.



Requisitos en la PC

| Python Versión 3.10 o superior (https://www.python.org/downloads/)
| Tkinter  Viene incluido con Python en Windows. En Linux puede requerir: `sudo apt install python3-tk` 
| Internet Solo la primera vez, para instalar la dependencia `cryptography` |

Durante la instalación de Python en Windows, marque la opción “Add Python to PATH”.


## Pasos para ejecutar el programilla ##

1. Abrir terminal en la carpeta del proyecto
Windows (PowerShell o CMD):

```powershell
cd "ruta\donde\este\privacy_medicus"
```

Ejemplo:

```powershell
cd "D:\Educación\proyecto python\privacy_medicus"
```

2. Instalar dependencias

```powershell
pip install -r requirements.txt
```

3. Ejecutar el programa

```powershell
python main.py
```

La primera ejecución crea automáticamente la base de datos y los usuarios de prueba en la carpeta `data/`. a menos que esa carpeta ya este hecha y ya tenga datos ahi.


Usuarios de prueba

| Usuario       | Contraseña  | Cédula       | Rol            |
|---------------|-------------|--------------|----------------|
| `admin`       | `admin123`  | `10000001` | Administrador  |
| `recepcion`   | `recep123`  | `10000002` | Recepcionista  |
| `dr.garcia`   | `medico123` | `10000003` | Médico         |
| `estudiante1` | `est123`    | `10000004` | Estudiante     |


Gracias por su lectura, esperamos una calificación de 20/20. humildemente jajaja.