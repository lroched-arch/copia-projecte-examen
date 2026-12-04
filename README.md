# Wannapop

Aplicació web de compravenda de segona mà feta amb **Flask**, desenvolupada com a Projecte 1 de 2n de DAW (Institut Joaquim Mir).

Els usuaris poden publicar productes, fer ofertes per productes d'altres usuaris i acceptar-les com a venedors. Hi ha tres rols: `admin`, `moderator` i `wanner`.

## Índex

1. [Requisits](#requisits)
2. [Entorn virtual de Python](#entorn-virtual-de-python)
3. [Fitxer de configuració (.env)](#fitxer-de-configuració-env)
4. [Base de dades](#base-de-dades)
5. [Correu electrònic](#correu-electrònic)
6. [Iniciar l'aplicació](#iniciar-laplicació)
7. [Usuaris de prova](#usuaris-de-prova)
8. [Debug amb Visual Studio Code](#debug-amb-visual-studio-code)
9. [Autores](#autores)

---

## Requisits

- Python 3.10 o superior
- Git
- Docker i Docker Compose (o Podman i podman-compose), només si es vol fer servir la base de dades o el servidor de correu dockeritzats

---

## Entorn virtual de Python

### Linux

Crea l'entorn:

    python3 -m venv .venv

L'activa:

    source .venv/bin/activate

Instal·la els requisits:

    pip install -r requirements.txt

### Windows

Crea l'entorn:

    python -m venv .venv

L'activa:

    .venv\Scripts\activate

Instal·la els requisits:

    pip install -r requirements.txt

### Altres comandes útils

Per actualitzar el fitxer de requisits després d'instal·lar un paquet nou:

    pip freeze > requirements.txt

Per desactivar l'entorn:

    deactivate

---

## Fitxer de configuració (.env)

L'aplicació llegeix la configuració d'un fitxer `.env` a l'arrel del projecte. Aquest fitxer **no es puja al repositori** perquè conté contrasenyes.

Crea'l a partir de la plantilla:

    cp .env.exemple .env

Després, edita el fitxer `.env` i omple els valors. Les variables més importants són:

| Variable | Descripció |
|---|---|
| `SECRET_KEY` | Clau secreta de Flask (sessions i CSRF) |
| `SQLALCHEMY_DATABASE_URI` | Cadena de connexió a la base de dades. Si no s'indica, es fa servir SQLite |
| `SQLALCHEMY_ECHO` | `True` per mostrar les consultes SQL al terminal |
| `MAIL_STARTTLS` | `True` per a Gmail, `False` per a Mailpit |
| `MAIL_AUTH` | `True` per a Gmail, `False` per a Mailpit |

Totes les variables estan explicades amb comentaris dins de `.env.exemple`.

---

## Base de dades

Gràcies a l'ORM SQLAlchemy, l'aplicació funciona amb **SQLite**, **PostgreSQL** o **MySQL** sense canviar el codi Python: només cal canviar `SQLALCHEMY_DATABASE_URI` al `.env`.

> Per compatibilitat amb SQLite, no es fan servir booleans a cap base de dades: els valors sí/no es guarden com a `INTEGER` (`0` / `1`).

### Opció A: SQLite (per defecte)

No cal configurar res. Si `SQLALCHEMY_DATABASE_URI` no està definida al `.env`, l'aplicació fa servir `sqlite/database.db`.

Per crear (o reiniciar) la base de dades amb les dades de prova:

    sqlite3 sqlite/database.db < sqlite/database.sql

### Opció B: PostgreSQL remot (Aiven)

1. Crea un servei PostgreSQL gratuït a [aiven.io](https://aiven.io/).
2. Executa l'script `postgres/database.sql` sobre la base de dades (per exemple, amb l'extensió *Database Client* de VS Code).
3. Posa la URI de connexió al `.env`:

        SQLALCHEMY_DATABASE_URI=postgresql+psycopg2://USUARI:CONTRASENYA@SERVIDOR:PORT/defaultdb?sslmode=require

### Opció C: PostgreSQL amb Docker

El fitxer `docker-compose.yml` aixeca un servidor PostgreSQL. **La primera vegada** que s'inicia, executa automàticament `postgres/database.sql` i crea les taules i les dades de prova.

    docker compose up -d db

(Amb Podman: `podman-compose up -d db`)

URI per al `.env`:

    SQLALCHEMY_DATABASE_URI=postgresql+psycopg2://my_app:my_app_pass@127.0.0.1:5432/my_app

Per esborrar la base de dades i tornar-la a crear des de zero (també cal fer-ho si es canvia l'usuari, la contrasenya o l'script SQL):

    docker compose down -v
    docker compose up -d db

### Opció D: MySQL remot (Aiven)

1. Instal·la els paquets necessaris (ja inclosos a `requirements.txt`):

        pip install PyMySQL cryptography

2. Crea un servei MySQL gratuït a [aiven.io](https://aiven.io/).
3. Executa l'script `mysql/database.sql` sobre la base de dades (per exemple, amb l'extensió *Database Client* de VS Code).
4. Posa la URI de connexió al `.env`:

        SQLALCHEMY_DATABASE_URI=mysql+pymysql://USUARI:CONTRASENYA@SERVIDOR:PORT/defaultdb

### Opció E: MySQL amb Docker

El fitxer `docker-compose.yml` aixeca un servidor MySQL. La primera vegada que s'inicia, executa automàticament `mysql/database.sql`.

URI per al `.env`:

    SQLALCHEMY_DATABASE_URI=mysql+pymysql://my_app:my_app_pass@127.0.0.1:3306/my_app


---

## Correu electrònic

L'aplicació envia correus (per exemple, per verificar el compte en registrar-se). Hi ha dues opcions, que es trien al `.env`.

### Gmail (correu real)

    MAIL_SENDER_NAME="el teu nom"
    MAIL_SENDER_ADDR="una adreça de gmail per enviar"
    MAIL_SENDER_PASSWORD="contrasenya d'aplicació de Google"
    MAIL_SMTP_SERVER="smtp.gmail.com"
    MAIL_SMTP_PORT=587
    CONTACT_ADDR="l'adreça on vols rebre els missatges de contacte"
    MAIL_STARTTLS=True
    MAIL_AUTH=True

Cal una **contrasenya d'aplicació** de Google, no la contrasenya normal del compte.

### Mailpit (proves en local)

Mailpit és un servidor de correu de proves: captura els correus i els mostra en una web, sense enviar-los de veritat.

    docker compose up -d mailpit

Configuració al `.env`:

    MAIL_SENDER_NAME="My App Robot"
    MAIL_SENDER_ADDR="no_respongueu@my_app.cat"
    MAIL_SENDER_PASSWORD="no importa"
    MAIL_SMTP_SERVER="127.0.0.1"
    MAIL_SMTP_PORT=1025
    CONTACT_ADDR="contacte@my_app.cat"
    MAIL_STARTTLS=False
    MAIL_AUTH=False

Els correus es poden veure a [http://127.0.0.1:8025](http://127.0.0.1:8025).

---

## Iniciar l'aplicació

Amb l'entorn virtual activat:

    flask run --debug

I obre un navegador a l'adreça: [http://127.0.0.1:5000](http://127.0.0.1:5000)

> Cada vegada que es modifica el `.env` cal aturar (`Ctrl + C`) i tornar a iniciar l'aplicació.

Per aixecar tots els serveis de Docker alhora (base de dades i Mailpit):

    docker compose up -d

---

## Usuaris de prova

L'script de la base de dades crea aquests usuaris:

| Rol | Email | Contrasenya |
|---|---|---|
| admin | `admin@mir.cat` | `patata` |
| moderator | `moderator@mir.cat` | `patata` |
| wanner | `w1@mir.cat` | `patata` |


---

## Debug amb Visual Studio Code

Des de l'opció `Run and Debug`, crea un fitxer anomenat `launch.json` amb el contingut següent:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Wannapop",
            "type": "python",
            "request": "launch",
            "module": "flask",
            "env": {
                "FLASK_APP": "app.py",
                "FLASK_DEBUG": "1"
            },
            "args": [
                "run",
                "--no-debugger",
                "--no-reload"
            ],
            "jinja": true,
            "justMyCode": true
        }
    ]
}
```


## Autores

- Lídia Roche
- Paula Ouro