# Chuleta examen Flask

Ejemplo gen�rico con **dos tablas**: `Curso` (1) \u2500\u2500 tiene muchos \u2500\u2500 `Alumno` (N).
Para el examen: cambia `Curso` / `Alumno` por las tablas que os den.

---

## 0. Antes de empezar: entender el c�digo que te dan

1. **Modelos** (`models/`): �qu� columnas tiene cada tabla? �Cu�l es la clave for�nea? �Qu� `relationship` hay?
2. **Rutas** (`routes/`): �qu� blueprints hay? �C�mo se llaman (`xxx_bp`)?
3. **Templates**: �hay un `base.html`? �Qu� bloques usa (`{% block content %}`)?
4. **Arranca la app** (`flask run --debug`) y haz clic por todo antes de tocar nada.

> \U0001f4a1 `flask routes` lista todas las URLs que existen.

---

# BLOQUE 1 � CONSULTAS Y CRUD

## 1. Modelos con relaci�n

```python
class Curso(db.Model):
    __tablename__ = "cursos"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String, nullable=False)

    alumnos = db.relationship("Alumno", back_populates="curso")          # lista

class Alumno(db.Model):
    __tablename__ = "alumnos"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String, nullable=False)
    nota = db.Column(db.Float, nullable=False)
    curso_id = db.Column(db.Integer, db.ForeignKey("cursos.id"), nullable=False)

    curso = db.relationship("Curso", back_populates="alumnos", uselist=False)  # uno
```

- `ForeignKey("cursos.id")` \u2192 **nombre de la TABLA** (`__tablename__`), en min�scula.
- `relationship("Curso")` \u2192 **nombre de la CLASE**.
- `back_populates` \u2192 el nombre de la relaci�n **en la otra clase**.
- Desde Python: `alumno.curso.nombre` � `curso.alumnos` (lista).

---

## 2. Listar (nivel 1)

**Ruta**

```python
@alumno_bp.route('/alumnos/list')
def alumnos_list():
    alumnos = db.session.execute(
        db.select(Alumno).order_by(Alumno.nombre)
    ).scalars().all()
    return render_template('alumnos/alumnos_list.html', alumnos=alumnos)
```

**Template**

```html
{% for alumno in alumnos %}
    <p>{{ alumno.nombre }} � {{ alumno.curso.nombre }}</p>
{% else %}
    <p>No hay alumnos</p>
{% endfor %}
```

> \u26a0\ufe0f `alumnos=alumnos`: el nombre de la **izquierda** es el que usa el template.

---

## 3. Ver uno (nivel 2)

```python
@alumno_bp.route('/alumnos/read/<int:id>')
def alumnos_read(id):
    alumno = db.get_or_404(Alumno, id)
    return render_template('alumnos/alumno_read.html', alumno=alumno)
```

Enlace desde la lista:

```html
<a href="{{ url_for('alumno_bp.alumnos_read', id=alumno.id) }}">Ver</a>
```

> `url_for('BLUEPRINT.FUNCION', parametros)` \u2192 el nombre de la **funci�n**, no la URL.

---

## 4. Filtrar y ordenar (nivel 3)

```python
db.select(Alumno).where(Alumno.nota >= 5)                       # aprobados
db.select(Alumno).where(Alumno.curso_id == id, Alumno.nota >= 5)  # coma = AND
db.select(Alumno).order_by(Alumno.nota.desc())                  # de mayor a menor
```

**OR**

```python
from sqlalchemy import or_
db.select(Alumno).where(or_(Alumno.nota < 5, Alumno.nota == 10))
```

---

## 5. Crear (nivel 5)

**Formulario** (`forms/alumno_form.py`)

```python
from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange

class AlumnoForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired(), Length(max=255)])
    nota = FloatField("Nota", validators=[DataRequired(), NumberRange(min=0, max=10)])
    curso_id = SelectField("Curso", coerce=int)
    submit = SubmitField("Guardar")
```

**Ruta** (GET muestra / POST guarda)

```python
@alumno_bp.route('/alumnos/create', methods=['GET', 'POST'])
@login_required
def alumnos_create():
    form = AlumnoForm()
    cursos = db.session.execute(db.select(Curso)).scalars().all()
    form.curso_id.choices = [(c.id, c.nombre) for c in cursos]   # opciones del select

    if form.validate_on_submit():
        alumno = Alumno()
        form.populate_obj(alumno)        # copia los campos del form al objeto
        db.session.add(alumno)
        db.session.commit()
        flash("Alumno creado", "success")
        return redirect(url_for('alumno_bp.alumnos_list'))

    return render_template('alumnos/alumno_create.html', form=form)
```

> `populate_obj` solo copia los campos que **tienen el mismo nombre** en el form y en el modelo.

**Template**

```html
<form method="POST">
    {{ form.csrf_token }}
    {{ form.nombre.label }} {{ form.nombre(class="form-control") }}
    {% for error in form.nombre.errors %}<span class="text-danger">{{ error }}</span>{% endfor %}
    {{ form.nota.label }} {{ form.nota(class="form-control") }}
    {{ form.curso_id.label }} {{ form.curso_id(class="form-select") }}
    {{ form.submit(class="btn btn-primary") }}
</form>
```

---

## 6. Editar

```python
@alumno_bp.route('/alumnos/update/<int:id>', methods=['GET', 'POST'])
@login_required
def alumnos_update(id):
    alumno = db.get_or_404(Alumno, id)
    form = AlumnoForm(obj=alumno)        # \u2190 rellena el form con los datos actuales
    form.curso_id.choices = [(c.id, c.nombre) for c in db.session.execute(db.select(Curso)).scalars()]

    if form.validate_on_submit():
        form.populate_obj(alumno)
        db.session.commit()              # no hace falta add: ya existe
        flash("Alumno actualizado", "success")
        return redirect(url_for('alumno_bp.alumnos_read', id=alumno.id))

    return render_template('alumnos/alumno_update.html', form=form, alumno=alumno)
```

---

## 7. Borrar

```python
@alumno_bp.route('/alumnos/delete/<int:id>', methods=['GET', 'POST'])
@login_required
def alumnos_delete(id):
    alumno = db.get_or_404(Alumno, id)
    form = DeleteForm()

    if form.validate_on_submit():
        db.session.delete(alumno)
        db.session.commit()
        flash("Alumno borrado", "success")
        return redirect(url_for('alumno_bp.alumnos_list'))

    return render_template('alumnos/alumno_delete.html', form=form, alumno=alumno)
```

> Si necesitas datos del objeto **despu�s** de borrarlo (para un correo, un flash\u2026), gu�rdalos en una variable **antes** del `delete`.

---

## 8. Buscador y paginaci�n (nivel 6)

**Template** (formulario GET)

```html
<form method="GET">
    <input type="text" name="search" value="{{ request.args.get('search', '') }}">
    <button type="submit">Buscar</button>
</form>
```

`name="search"` \u2192 URL `?search=pepe` \u2192 `request.args.get('search')`

**Ruta**

```python
search = request.args.get('search')
page = request.args.get('page', 1, type=int)

query = db.select(Alumno)
if search:                                       # solo si han buscado algo
    query = query.where(Alumno.nombre.like(f"%{search}%"))
query = query.order_by(Alumno.nombre)

pagination = db.paginate(query, page=page, per_page=10, error_out=False)
return render_template('alumnos/alumnos_list.html',
                       alumnos=pagination.items, pagination=pagination)
```

> A `db.paginate` se le pasa la consulta **sin** `execute`.

**Botones**

```html
{% if pagination.has_prev %}
<a href="{{ url_for(request.endpoint, page=pagination.prev_num, search=request.args.get('search'), **request.view_args) }}">Anterior</a>
{% endif %}
{% if pagination.has_next %}
<a href="{{ url_for(request.endpoint, page=pagination.next_num, search=request.args.get('search'), **request.view_args) }}">Siguiente</a>
{% endif %}
```

> `**request.view_args` siempre al **final**.

---

## 9. Filtrar por la otra tabla: `join` (nivel 7)

Cuando el filtro est� en **otra tabla**:

```python
# Alumnos de los cursos que se llaman "DAW"
alumnos = db.session.execute(
    db.select(Alumno)
    .join(Alumno.curso)                          # \u2190 a trav�s de la relaci�n
    .where(Curso.nombre == "DAW")
).scalars().all()
```

| Filtras por\u2026 | �join? |
|---|---|
| `Alumno.curso_id` (est� en alumnos) | \u274c |
| `Curso.nombre` (est� en cursos) | \u2705 `.join(Alumno.curso)` |

**Productos de una categor�a** = **alumnos de un curso** \u2192 no hace falta consulta:

```python
curso = db.get_or_404(Curso, id)
curso.alumnos          # ya es la lista
```

---

## 10. Totales y estad�sticas (nivel 8)

```python
media = db.session.execute(
    db.select(db.func.avg(Alumno.nota)).where(Alumno.curso_id == id)
).scalar() or 0

total = db.session.execute(
    db.select(db.func.count(Alumno.id)).where(Alumno.nota >= 5)
).scalar() or 0
```

| Funci�n | SQL |
|---|---|
| `db.func.sum(col)` | `SUM` |
| `db.func.count(col)` | `COUNT` |
| `db.func.avg(col)` | `AVG` |
| `db.func.max(col)` / `min` | `MAX` / `MIN` |

- **Qu� columna** \u2192 dentro del `func`. **Qu� filas** \u2192 en el `where`.
- `.scalar()` = un solo valor. `or 0` = si no hay filas, `None` \u2192 `0`.
- En el template, dos decimales: `{{ "%.2f"|format(media) }}`

**Contar en el template** (m�s f�cil): `{{ curso.alumnos | length }}`

**Agrupar en el template**

```html
{% for caja in alumnos | groupby('curso_id') %}
    <h3>{{ caja.list[0].curso.nombre }}</h3>
    {% for alumno in caja.list %} ... {% endfor %}
{% endfor %}
```

---

## 11. Restricciones / condiciones de guarda (nivel 9)

Patr�n: **comprobar \u2192 si falla, avisar y salir** (`return`).

```python
curso = db.get_or_404(Curso, id)

# No se puede borrar un curso con alumnos
if curso.alumnos:
    flash("No se puede borrar un curso con alumnos", "error")
    return redirect(url_for('curso_bp.cursos_list'))      # \u26a0\ufe0f el return

# Solo el propietario puede editar
if curso.owner_id != current_user.id:
    abort(403)
```

- `flash` + `return redirect` \u2192 avisas y vuelves.
- `abort(403)` \u2192 prohibido. `abort(404)` \u2192 no existe. (`from flask import abort`)

**Atributo calculado** (`@property`) en el modelo:

```python
@property
def aprobado(self):
    return self.nota >= 5
```

Template: `{% if alumno.aprobado %}`. \u26a0\ufe0f **No** se puede usar en un `.where()` (es Python, no SQL).

---

# BLOQUE 2 � USUARIOS Y SEGURIDAD

## A. Proteger rutas

```python
from flask_login import login_required, current_user

@login_required          # debajo del @route
def ...:
    current_user.id      # el usuario conectado
```

Template: `{% if current_user.is_authenticated %} ... {% endif %}`

## B. Registro

```python
from werkzeug.security import generate_password_hash

if form.validate_on_submit():
    user = User()
    form.populate_obj(user)
    user.password = generate_password_hash(form.password.data)   # \u26a0\ufe0f cifrada
    user.verified = 0
    user.email_token = secrets.token_urlsafe(20)
    db.session.add(user)
    db.session.commit()
    mail_manager.send_verify_msg(user)                           # despu�s del commit
    flash("Revisa tu correo para verificar la cuenta", "success")
    return redirect(url_for('auth_bp.login'))
```

Form con repetici�n de contrase�a:

```python
password = PasswordField("Contrase�a", validators=[DataRequired(), Length(min=8)])
password2 = PasswordField("Repite", validators=[DataRequired(), EqualTo('password')])
```

## C. Login / logout

```python
from werkzeug.security import check_password_hash
from flask_login import login_user, logout_user

if form.validate_on_submit():
    user = db.session.execute(
        db.select(User).where(User.email == form.email.data)
    ).scalar_one_or_none()

    if user and check_password_hash(user.password, form.password.data):
        if user.verified == 0:
            flash("Tienes que verificar tu correo", "error")
            return redirect(url_for('auth_bp.login'))
        login_user(user)
        return redirect(url_for('main_bp.index'))

    flash("Email o contrase�a incorrectos", "error")
```

```python
@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main_bp.index'))
```

## D. Contrase�as: generate vs check

| Funci�n | Para qu� |
|---|---|
| `generate_password_hash(nueva)` | **Guardar** (registro, cambio) |
| `check_password_hash(hash_bd, escrita)` | **Comprobar** \u2192 `True`/`False` (login, contrase�a actual) |

- Primero el **hash** de la BD, despu�s lo **escrito** en el form.
- El hash es de un solo sentido: no se puede descifrar, solo comparar.

## E. Cambio de contrase�a

```python
if form.validate_on_submit():
    if not check_password_hash(current_user.password, form.current_password.data):
        flash("La contrase�a actual no es correcta", "error")
        return redirect(url_for('profile_bp.change_password'))
    current_user.password = generate_password_hash(form.new_password.data)
    db.session.commit()
    flash("Contrase�a cambiada", "success")
    return redirect(url_for('profile_bp.profile'))
```

Form: `current_password`, `new_password` (`Length(min=8)`), `new_password2` (`EqualTo('new_password')`).

## F. Verificaci�n por correo

1. Al registrarse: `verified = 0` + `email_token` aleatorio.
2. Se env�a un correo con un enlace a `/verify/<id>/<token>`:
   ```python
   url_for("auth_bp.verificar", user_id=user.id, email_token=user.email_token, _external=True)
   ```
   `_external=True` \u2192 URL completa con `http://...` (necesaria en un correo).
3. Ruta de verificaci�n:
   ```python
   @auth_bp.route('/verify/<int:user_id>/<email_token>')
   def verificar(user_id, email_token):
       user = db.get_or_404(User, user_id)
       if user.email_token != email_token:
           flash("Enlace no v�lido", "error")
           return redirect(url_for('auth_bp.login'))
       user.verified = 1
       db.session.commit()
       flash("Cuenta verificada, ya puedes entrar", "success")
       return redirect(url_for('auth_bp.login'))
   ```
4. En el login: si `verified == 0` \u2192 no deja entrar.

## G. Roles y permisos

```python
@hr.require_wanner_role.require(http_exception=403)   # decorador de rol (el del proyecto)

if current_user.role.name != "admin":                  # o comprobarlo a mano
    abort(403)
```

Template: `{% if current_user.role.name == "admin" %} ... {% endif %}`

---

# BLOQUE 3 � CORREOS

## C�mo funciona `helper_mail.py`

| Parte | Qu� hace |
|---|---|
| `init_app` | coge los datos del `.env` (servidor, puerto, remitente\u2026) |
| `send_xxx_msg(...)` | **escribe** el correo (asunto + texto) |
| `__send_mail(...)` | **env�a** el correo (privado: solo desde dentro de la clase) |

```
ruta \u2192 mail_manager.send_xxx_msg(objeto) \u2192 self.__send_mail(...) \u2192 servidor de correo
```

## A�adir un correo nuevo

**1. M�todo en `helper_mail.py`**

```python
    def send_alumno_aprobado(self, alumno):
        subject = "�Has aprobado!"
        content = f"""Hola {alumno.nombre},

Has aprobado {alumno.curso.nombre} con un {alumno.nota}.

El equipo"""

        self.__send_mail(
            dst_name = alumno.nombre,
            dst_addr = alumno.email,
            subject = subject,
            content = content
        )
```

- Los par�metros son lo que llega **desde la ruta**. El asunto y el texto se escriben **dentro**.
- Las l�neas dentro de `"""` van **pegadas a la izquierda** (si no, los espacios salen en el correo).
- Desde un objeto llegas a todo: `offer.buyer.email`, `alumno.curso.nombre`\u2026

**2. Llamada desde la ruta, DESPU�S del `commit`**

```python
db.session.commit()
mail_manager.send_alumno_aprobado(alumno)
```

**Varios destinatarios** \u2192 `for` en la ruta, un correo cada uno:

```python
for alumno in curso.alumnos:
    mail_manager.send_xxx(alumno)
```

## Gmail vs Mailpit (`.env`)

| | Gmail | Mailpit |
|---|---|---|
| Servidor | `smtp.gmail.com` | `127.0.0.1` |
| Puerto | `587` | `1025` |
| `MAIL_STARTTLS` | `True` | `False` |
| `MAIL_AUTH` | `True` | `False` |

Mailpit: los correos se ven en `http://127.0.0.1:8025`. Cambiar el `.env` \u2192 **reiniciar Flask**.

> En `config.py`, el texto del `.env` se pasa a booleano: `environ.get('X', 'True').lower() == 'true'` (`"False"` como texto contar�a como verdadero).

---

# REPASO FINAL � ERRORES QUE ME HAN PASADO

| S�ntoma | Revisa |
|---|---|
| La lista sale vac�a o sale el `{% else %}` | �el nombre del `render_template` coincide con el del `{% for %}`? |
| `'X' object has no attribute 'buyer'` (o similar) | �le pasas el **objeto correcto**? (ej. `AcceptedOffer` en lugar de `Offer`) |
| `'Result' object has no attribute 'where'` | has cerrado el `execute( )` demasiado pronto |
| `MultipleResultsFound` | `scalar_one_or_none()` con varias filas \u2192 `.scalars().all()` |
| `UnboundLocalError` | usas una variable antes de crearla |
| La condici�n de guarda no para | falta el `return` delante del `redirect` |
| `View function mapping is overwriting...` | dos funciones con el mismo nombre |
| `urls must start with a leading slash` | falta la `/` al principio de la ruta |
| `NameError: or_` / `abort` | falta el import |
| Un m�todo �desaparece� | hay otro con el mismo nombre m�s abajo en la clase |
| El correo sale con espacios raros | l�neas indentadas dentro de `"""` |
| Una opci�n del `.env` en `False` se comporta como `True` | no la has convertido a booleano en `config.py` |
| Sale 0 / vac�o y est�s segura de que hay datos | mira la BD con una consulta SQL y con un `print()` en la ruta |

### Orden dentro de una ruta POST

```
1. buscar el objeto (get_or_404)
2. condiciones de guarda (403, flash + return)
3. form.validate_on_submit()
4. cambios \u2192 add \u2192 commit
5. correos / logs (despu�s del commit)
6. flash + return redirect
```