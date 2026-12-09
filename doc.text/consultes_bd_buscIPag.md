# Coger datos de la BD en una ruta (Flask + SQLAlchemy)

Chuleta con los ejemplos de Wannapop.

---

## 0. La regla de oro

```
1. Construir la consulta   →  db.select(...).join(...).where(...).order_by(...)
2. Ejecutarla              →  db.session.execute( CONSULTA COMPLETA )
3. Elegir el formato       →  .scalars().all()  /  .scalar()  /  .scalar_one_or_none()
4. Guardarla en una variable y pasarla al template
```

⚠️ **Todo lo que es consulta va DENTRO del `execute( )`.** Si cierras el paréntesis demasiado pronto, el `.where()` o el `.order_by()` dan error.

```python
# ❌ MAL
db.session.execute(db.select(Offer)).where(...)

# ✅ BIEN
db.session.execute(db.select(Offer).where(...)).scalars().all()
```

---

## 1. UN objeto por su id

### Si no existe → error 404 (lo más habitual)

```python
user = db.get_or_404(User, id)
offer = db.get_or_404(Offer, offer_id)
```

### Si no existe → `None` (para comprobarlo tú con un `if`)

```python
bloqueado = db.session.get(BlockedUser, current_user.id)

if bloqueado:
    flash("Estás bloqueado", "error")
    return redirect(url_for('main_bp.index'))
```

---

## 2. Una LISTA de objetos

```python
users = db.session.execute(
    db.select(User).order_by(User.name)
).scalars().all()
```

### Con filtro (`where`)

```python
offers = db.session.execute(
    db.select(Offer)
    .where(Offer.buyer_id == current_user.id, Offer.active == 0)
    .order_by(Offer.created.desc())
).scalars().all()
```

- Varias condiciones separadas por coma = **AND**.
- `.desc()` = de mayor a menor.

### Con `OR` y búsqueda de texto (`like`): el buscador

`search` es **la palabra que el usuario ha escrito en el buscador**. Viaja así:

```
input name="search"  →  URL ?search=marta  →  request.args.get('search')  →  variable search  →  .where(...)
```

**1. Template:** formulario GET con un input `name="search"`

```html
<form method="GET">
    <input type="text" name="search" value="{{ request.args.get('search', '') }}">
    <button type="submit">Buscar</button>
</form>
```

- El `name="search"` se convierte en `?search=...` en la URL.
- El `value=...` hace que la palabra **se quede escrita** después de buscar.

**2. Ruta:** recoger la palabra de la URL y filtrar solo si han buscado algo

```python
from sqlalchemy import or_

search = request.args.get('search')     # "marta", o None si no han buscado

query = db.select(User)

if search:                              # sin este if, buscaría "%None%"
    query = query.where(
        or_(User.name.like(f"%{search}%"), User.email.like(f"%{search}%"))
    )

users = db.session.execute(query.order_by(User.name)).scalars().all()
```

- `request.args` = todo lo que va después del `?` en la URL.
- `like(f"%{search}%")` = «que contenga la palabra» (`%` = cualquier texto delante o detrás).
- `or_(...)` = que coincida con el nombre **o** con el email.

---

## 3. Lista con `join` (el filtro está en otra tabla)

Cuando la condición **no está en la tabla que buscas**, haz un `join` a través de la relación.

```python
# Ofertas de MIS productos (seller_id está en products, no en offers)
offers = db.session.execute(
    db.select(Offer)
    .join(Offer.product)
    .where(Product.seller_id == current_user.id, Offer.accepted_offer == None)
    .order_by(Offer.product_id, Offer.offer.desc())
).scalars().all()
```

| Si filtras por… | ¿`join`? |
|---|---|
| `Offer.buyer_id` (está en `offers`) | ❌ No |
| `Product.seller_id` (está en `products`) | ✅ `.join(Offer.product)` |

### Filtrar por una relación

```python
Offer.accepted_offer != None   # tiene aceptación
Offer.accepted_offer == None   # no tiene aceptación
```

---

## 4. UN solo número (suma, recuento…)

```python
total_sales = db.session.execute(
    db.select(db.func.sum(Offer.offer))
    .join(Offer.product)
    .where(Product.seller_id == current_user.id, Offer.accepted_offer != None)
).scalar() or 0
```

- `db.func.sum(columna)` → `SUM()` de SQL. **Qué columna** se suma va en el `sum`; **qué filas**, en el `where`.
- `db.func.count(Offer.id)` → cuántas hay.
- `.scalar()` → un solo valor.
- `or 0` → si no hay filas, SQL devuelve `None`; así queda `0`.

---

## 5. UN objeto buscado por otro campo (no por id)

```python
user = db.session.execute(
    db.select(User).where(User.email == email)
).scalar_one_or_none()
```

- Devuelve el objeto o `None`.
- ⚠️ Si hay **más de uno**, da error (`MultipleResultsFound`). Úsalo solo cuando el campo es único (email, nombre…).

---

## 6. Paginación

```python
page = request.args.get('page', 1, type=int)

query = db.select(User).order_by(User.name)
pagination = db.paginate(query, page=page, per_page=10, error_out=False)

return render_template('users/users_list.html',
                       users=pagination.items, pagination=pagination)
```

- A `db.paginate` se le pasa la **consulta sin ejecutar** (sin `execute`).
- `pagination.items` → los objetos de esa página.
- En el template: `pagination.has_prev`, `has_next`, `prev_num`, `next_num`.

---

## 7. Sin consulta: navegar por las relaciones

Si ya tienes un objeto, llegas a los otros con el punto, sin escribir ninguna consulta:

```python
offer = db.get_or_404(Offer, offer_id)

offer.buyer                          # el comprador (User)
offer.product                        # el producto (Product)
offer.product.seller                 # el vendedor (User)
offer.product.offers                 # todas las ofertas del producto (lista)
offer.accepted_offer                 # la aceptación o None
offer.accepted_offer.instructions    # las instrucciones

user.products                        # productos del usuario (lista)
user.offers                          # ofertas que ha HECHO como comprador
```

### Y `current_user` = el usuario conectado (no hace falta buscarlo)

```python
current_user.id
current_user.name
```

---

## 8. Pasar las variables al template

```python
return render_template('sales/sales_inactive.html', offers=offers)
#                                                   ↑      ↑
#                                    nombre en Jinja      variable de Python
```

⚠️ **El nombre de la IZQUIERDA del `=` es el que usas en el template.**

```html
{% for offer in offers %}  ← tiene que coincidir con "offers="
```

Si no coincide, Jinja **no da error**: la trata como vacía y sale el `{% else %}`.

---

## 9. Resumen: ¿qué pongo al final?

| Quiero… | Final | Devuelve |
|---|---|---|
| un objeto por id (404 si no existe) | `db.get_or_404(Modelo, id)` | objeto |
| un objeto por id (`None` si no existe) | `db.session.get(Modelo, id)` | objeto o `None` |
| una lista | `.scalars().all()` | lista `[...]` |
| un solo objeto por otro campo | `.scalar_one_or_none()` | objeto o `None` |
| un número (sum, count) | `.scalar()` | número o `None` |
| una página | `db.paginate(query, ...)` | objeto `pagination` |

---

## 10. Errores típicos

| Error | Causa |
|---|---|
| `'Result' object has no attribute 'where'` | has cerrado el `execute( )` antes del `.where()` |
| `MultipleResultsFound` | `scalar_one_or_none()` con más de un resultado → usa `.scalars().all()` |
| `UnboundLocalError` | usas una variable antes de crearla (ej.: `user.id` antes de `user = db.get_or_404(...)`) |
| la lista sale vacía en el template | el nombre del `render_template` no coincide con el del `{% for %}` |
| sale 0 o vacío y estás segura de que hay datos | comprueba los datos en la BD con una consulta SQL |
| `@property` dentro de `.where()` no funciona | el `where` es SQL: usa columnas reales (`Offer.active == 0`) |