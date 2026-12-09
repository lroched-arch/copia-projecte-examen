# `loop` dentro de un `{% for %}` (Jinja)

Dentro de cualquier `for` de Jinja tienes gratis la variable **`loop`**, que te dice en qué vuelta estás:

| Variable | Qué vale |
|---|---|
| `loop.index` | 1, 2, 3… (empieza en **1**) |
| `loop.index0` | 0, 1, 2… (empieza en **0**) |
| `loop.first` | `True` en la primera vuelta |
| `loop.last` | `True` en la última vuelta |
| `loop.length` | el total de elementos |

## Ejemplo: una clasificación con la posición

```html
{% for corredor in corredores %}
    <tr>
        <td>{{ loop.index }}</td>
        <td>{{ corredor.nombre }}</td>
        <td>{{ corredor.tiempo_min }} min</td>
    </tr>
{% endfor %}
```

## Ejemplo: destacar al primero

```html
{% for corredor in corredores %}
    <li class="{{ 'fw-bold' if loop.first }}">{{ loop.index }}. {{ corredor.nombre }}</li>
{% endfor %}
```

## Para recordar

- `loop.index` es la **posición** solo si la lista **ya viene ordenada** desde la consulta (`order_by`).
- Si mezclas elementos que no tienen que contar (por ejemplo, los abandonos), las posiciones salen mal. Haz **dos listas** (dos consultas) y **dos `for`**.
- `loop` solo existe **dentro** del `for`.