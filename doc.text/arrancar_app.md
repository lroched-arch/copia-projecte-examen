# Arrancar la app del examen (SQLite)

El zip traer�:
- un **`.env.exemple`** \u2192 la plantilla de configuraci�n
- una **base de datos inicial** (algo como `sqlite/database.db.initial.db`) \u2192 la copia limpia con los datos de prueba

> \u26a0\ufe0f Antes de nada: **lee el `README.md`** del zip. Si explica otra cosa, haz lo que diga.

---

## 1. Entorno virtual

```bash
cd carpeta-del-proyecto
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

\u2705 El prompt de la terminal empieza por `(.venv)`.

---

## 2. El `.env`

```bash
cp .env.exemple .env
```

�brelo y mira la l�nea **`SQLALCHEMY_DATABASE_URI`**:

| Si\u2026 | Qu� haces |
|---|---|
| no est� o est� comentada (`#`) | nada: `config.py` usa el SQLite por defecto |
| hay una URI de PostgreSQL / MySQL activa | com�ntala con `#` |
| hay una URI `sqlite:///...` activa | mira a qu� archivo apunta (paso 3) |

---

## 3. La base de datos: copiar la inicial

Mira en `config.py` (o en el `.env`) **a qu� archivo** apunta. Normalmente:

```python
default_db_uri = "sqlite:///" + basedir + "/sqlite/database.db"
```

Esto quiere decir que la app busca **`sqlite/database.db`**.

El `.initial` es la **copia de seguridad limpia**. **No se usa directamente**: se copia con el nombre que espera la app:

```bash
cp sqlite/database.db.initial.db sqlite/database.db
```

(Adapta los nombres a los que haya en el zip: `ls sqlite/` para verlos.)

> \U0001f4a1 As�, el `.initial` queda intacto. Si estropeas los datos durante el examen, vuelve a copiarlo y ya tienes la base de datos como al principio.

### Si en lugar del `.initial` hay un `.sql`

```bash
sqlite3 sqlite/database.db < sqlite/database.sql
```

(Si `sqlite3` no existe: `sudo dnf install sqlite` en Fedora.)

---

## 4. Arrancar

```bash
flask run --debug
```

Si dice `Could not locate a Flask application`:

```bash
flask --app app run --debug
```

Abre **http://127.0.0.1:5000**

---

## 5. Comprobar

- [ ] La web carga
- [ ] Salen los datos (listados con contenido)
- [ ] Puedo hacer login con un usuario de prueba (mira el README)

| Error | Causa | Soluci�n |
|---|---|---|
| `no such table: ...` | la app abre un `.db` vac�o o que no existe | comprueba el nombre y la carpeta del paso 3 |
| `unable to open database file` | la carpeta del `.db` no existe o la ruta est� mal | mira la ruta de `config.py` |
| `ModuleNotFoundError` | no est� activado el `.venv` o falta `pip install` | paso 1 |
| `Could not locate a Flask application` | Flask no sabe cu�l es la app | `flask --app app run --debug` |
| Los datos no son los que esperaba | el `.env` apunta a otra base de datos | paso 2 |

---

## Volver a empezar de cero (durante el examen)

```bash
cp sqlite/database.db.initial.db sqlite/database.db
```

Sobrescribe la base de datos con la copia limpia. Reinicia Flask (`Ctrl + C` y `flask run --debug`).

---

## Ver la base de datos (opcional)

Con la extensi�n **Database Client** de VS Code: conexi�n nueva \u2192 **SQLite** \u2192 selecciona `sqlite/database.db`.
As� puedes ver las tablas y comprobar si se han guardado los datos.