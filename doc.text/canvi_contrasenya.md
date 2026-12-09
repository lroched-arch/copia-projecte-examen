# Cambio de contraseña

## 1. Formulario (`forms/`)

Clase `ChangePasswordForm`:

| Campo | Tipo | Validadores |
|---|---|---|
| `current_password` | `PasswordField` | `DataRequired` |
| `new_password` | `PasswordField` | `DataRequired`, `Length(min=8)` |
| `new_password2` | `PasswordField` | `DataRequired`, `EqualTo('new_password')` |
| `submit` | `SubmitField` | — |

## 2. Ruta (GET + POST)

Decorador: `@login_required`

- **GET:** enseña el formulario.
- **POST**, si `form.validate_on_submit()`:
  1. Comprobar la contraseña actual:

     ```python
     check_password_hash(current_user.password, form.current_password.data)
     ```

     Si es `False`: flash de error y redirect.
  2. Guardar la nueva cifrada:

     ```python
     current_user.password = generate_password_hash(form.new_password.data)
     ```

  3. `db.session.commit()`
  4. Flash de éxito y redirect (por ejemplo, a `/profile`).

## 3. Template

El formulario con los 3 campos, `{{ form.csrf_token }}` y los errores de cada campo.

## 4. Enlace

Un botón o enlace para llegar a la página, por ejemplo desde el perfil.

---

## Recordatorio

| Función | Para qué | Ejemplo |
|---|---|---|
| `generate_password_hash(nueva)` | **Guardar** una contraseña | registro, cambio de contraseña |
| `check_password_hash(hash, escrita)` | **Comprobar** una contraseña → `True` / `False` | login, contraseña actual |

- En `check_password_hash`, **primero el hash** (`current_user.password`, el de la base de datos) y **después lo que ha escrito** el usuario (`form.current_password.data`).
- `new_password2` **no se guarda**: solo sirve para comprobar que las dos coinciden.
- El hash es de un solo sentido: no se puede recuperar la contraseña original, solo comparar.