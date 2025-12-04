# Gestor de Contactos — Instrucciones para macOS

Resumen rápido
- Esta app es una aplicación Flask que usa MySQL (PyMySQL/SQLAlchemy).
- No subas credenciales ni la base de datos a GitHub. Usa `.env` local (listado en `.gitignore`).

Requisitos
- macOS (zsh)
- Python 3.8+ (recomiendo 3.10–3.14)
- XAMPP MySQL (ya lo usas) o Docker
- Git (para subir el repo)

1) Clonar / posicionarse

```bash
cd "<carpeta-donde-quieres>"
# Si ya tienes el proyecto local no es necesario clonar
cd "/Users/hugosotelo/Documents/Visual Studio/gestor de contactos 2/gestor-contactos"
```

2) Crear y activar entorno virtual

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

3) Configurar variables de entorno
- Crea un archivo `.env` (no lo subas) o exporta las variables en tu shell.

Ejemplo `.env` (no lo incluyas en el repo):

```env
DB_USER=root
DB_PASS=
DB_HOST=127.0.0.1
DB_NAME=gestor_contactos
SECRET_KEY=cambia-esta-clave
PORT=5000
HOST=127.0.0.1
```

Exportar en la sesión actual (si no usas `.env`):

```bash
export DB_USER='root'
export DB_PASS=''
export DB_HOST='127.0.0.1'
export DB_NAME='gestor_contactos'
export SECRET_KEY='cambia-esta-clave'
```

4) Crear la base de datos (si no existe)

Usando cliente mysql (XAMPP):

```bash
# Si root no tiene contraseña (XAMPP):
mysql -u root -e "CREATE DATABASE IF NOT EXISTS gestor_contactos CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# Si root tiene contraseña:
# mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS gestor_contactos CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

5) Recrear tablas y crear usuario admin

```bash
python recreate_db.py
python create_admin.py
```

6) Ejecutar la aplicación

```bash
python app.py
# o si prefieres usando flask:
export FLASK_APP=app.py
flask run --host=127.0.0.1 --port=5000
```

Abre `http://127.0.0.1:5000` en tu navegador. Credenciales admin por defecto (si ejecutaste `create_admin.py`): `admin` / `admin123`.

Opcional: usar Docker para MySQL

```bash
docker run --name gestor-mysql -e MYSQL_ROOT_PASSWORD=root -e MYSQL_DATABASE=gestor_contactos -e MYSQL_USER=gestor -e MYSQL_PASSWORD=tu_pass -p 3306:3306 -d mysql:8.0
# Espera 10-15s a que esté listo
```

Git / GitHub — buenas prácticas
- No subas `venv/`, `.env`, ni archivos de DB. `.gitignore` ya contiene reglas útiles.
- Incluye `.env.example` (ya en el repo) con variables de ejemplo.

Comandos básicos para publicar en GitHub:

```bash
git init
git add .
git commit -m "Proyecto inicial - gestor de contactos"
# Crea el repo en GitHub (web o `gh repo create`) y luego:
git remote add origin git@github.com:tu_usuario/NOMBRE-REPO.git
git branch -M main
git push -u origin main
```

Si accidentalmente subiste secretos: revoca las credenciales inmediatamente.

Preguntas / Troubleshooting
- Error de conexión MySQL: revisa `DB_USER`, `DB_PASS`, `DB_HOST` y que MySQL esté iniciado.
- CSRF token missing: asegúrate de definir `SECRET_KEY` antes de arrancar.
- Módulo no encontrado: activa el `venv` e instala `requirements.txt`.

Si quieres, puedo:
- Añadir este README al repo (ya lo agregué).
- Crear un `schema.sql` con `mysqldump --no-data` si prefieres compartir solo el esquema.

---
Si quieres, ahora te guío para inicializar git y subir el repo paso a paso desde tu máquina: ¿empezamos con `git init` y te doy los comandos exactos? 
