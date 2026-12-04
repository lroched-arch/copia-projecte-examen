# Añadir una columna nueva a una tabla que ya existe

**Ejemplo:** columna `role` en la tabla `users`

> ⚠️ Siempre son **3 sitios**. Si falta uno, peta.

| # | Dónde | Qué haces |
|---|---|---|
| 1 | Mi BD actual (SQLiteStudio) | `ALTER TABLE` |
| 2 | `sqlite/database.sql` | Editar el `CREATE TABLE` |
| 3 | `models/user.py` | Añadir el `db.Column` |

---

## 1) Mi BD actual → `ALTER TABLE`

Se ejecuta **una vez** en SQLiteStudio. No borra los datos que ya hay.

```sql
ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'wanner';
```

- Usa el nombre de la **tabla** (`__tablename__ = "users"`), no el de la clase (`User`).
- En SQL, `DEFAULT` va **sin `=`**: `DEFAULT 'wanner'`.
- Si pones `NOT NULL` en una tabla que ya tiene filas, es **obligatorio** poner también `DEFAULT`. Ese es el valor que reciben las filas que ya existían.
- Acaba con `;`.

---

## 2) `sqlite/database.sql` → editar el `CREATE TABLE`

Aquí **no** se pone `ALTER`. Este archivo sirve para crear la BD desde cero (compañera, profe, Docker).

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    -- ...
    role TEXT NOT NULL DEFAULT 'wanner',                 -- línea nueva
    created DATETIME NOT NULL DEFAULT (DATETIME('now'))  -- la última, SIN coma
);
```

- Dentro del `CREATE` cada línea es: **nombre + tipo + restricciones**, sin `ALTER` ni `ADD COLUMN`.
- Cada línea acaba en coma, **excepto la última**.

---

## 3) El modelo → `models/user.py`

```python
class User(db.Model):
    __tablename__ = "users"
    # ...
    role = db.Column(db.String, nullable=False, default="wanner")
```

- El nombre del atributo es el mismo que el de la columna en la BD.

### Traducción SQL → Python

| SQL | Python (SQLAlchemy) |
|---|---|
| `TEXT` | `db.String` |
| `INTEGER` | `db.Integer` |
| `REAL` | `db.Float` |
| `DATETIME` | `db.DateTime` |
| `NOT NULL` | `nullable=False` |
| `DEFAULT 'x'` | `default="x"` (en Python **sí** lleva `=`) |
| `UNIQUE` | `unique=True` |

---

## Variante: la columna nueva es una FOREIGN KEY

Ejemplo: `role_id`, que apunta a la tabla `roles`.

**1) BD actual**

```sql
ALTER TABLE users ADD COLUMN role_id INTEGER REFERENCES roles(id);
```

> ⚠️ En SQLite, una columna con `REFERENCES` añadida con `ALTER` tiene que poder ser `NULL`. No admite `NOT NULL` + `DEFAULT`.

**2) `database.sql`**

```sql
CREATE TABLE users (
    -- ...
    role_id INTEGER NOT NULL,
    -- ...
    FOREIGN KEY (role_id) REFERENCES roles(id)
);
```

**3) Modelo**

```python
role_id = db.Column(db.Integer, db.ForeignKey("roles.id"))
role = db.relationship("Role")   # opcional, para poder usar user.role.name
```

---

## Después (si el enunciado lo pide)

- **Formulario** (`forms/`): añadir el campo si lo tiene que rellenar el usuario.
- **Ruta**: guardar el valor con `user.role = form.role.data`.
- **Plantilla**: mostrarlo con `{{ user.role }}`.
- **Reiniciar `flask run`** después de tocar el modelo.