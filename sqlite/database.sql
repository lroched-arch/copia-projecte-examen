-- 1. BORRAR TABLAS (de arriba de la torre hacia abajo)
DROP TABLE IF EXISTS blocked_products;
DROP TABLE IF EXISTS blocked_users;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS roles;

-- 2. CREAR TABLAS (de abajo de la torre hacia arriba)
CREATE TABLE roles (
	id INTEGER PRIMARY KEY AUTOINCREMENT,
	name TEXT NOT NULL UNIQUE
);

CREATE TABLE categories (
	id INTEGER PRIMARY KEY AUTOINCREMENT,
	name TEXT NOT NULL UNIQUE
);

CREATE TABLE users (
	id INTEGER PRIMARY KEY AUTOINCREMENT,
	name TEXT NOT NULL UNIQUE,
	email TEXT NOT NULL UNIQUE,
	password TEXT NOT NULL,
	avatar TEXT NOT NULL,
	role_id INTEGER NOT NULL,
	created DATETIME NOT NULL DEFAULT (DATETIME('now')),
	updated DATETIME NOT NULL DEFAULT (DATETIME('now')),
	FOREIGN KEY (role_id) REFERENCES roles (id)
);

DROP TABLE IF EXISTS products;
CREATE TABLE products (
	id INTEGER PRIMARY KEY AUTOINCREMENT,
	title TEXT NOT NULL,
	description TEXT NOT NULL,
	photo TEXT NOT NULL,
	price DECIMAL(10, 2) NOT NULL,
	category_id INTEGER NOT NULL,
	seller_id INTEGER NOT NULL,
	created DATETIME NOT NULL DEFAULT (DATETIME('now')),
	updated DATETIME NOT NULL DEFAULT (DATETIME('now')),
	FOREIGN KEY (category_id) REFERENCES categories (id),
	FOREIGN KEY (seller_id) REFERENCES users (id)
);

DROP TABLE IF EXISTS blocked_users;
CREATE TABLE blocked_users (
	user_id INTEGER PRIMARY KEY,
	moderator_id INTEGER NOT NULL,
	reason TEXT NOT NULL,
	created DATETIME NOT NULL DEFAULT (DATETIME('now')),
	FOREIGN KEY (user_id) REFERENCES users (id),
	FOREIGN KEY (moderator_id) REFERENCES users (id)
);

DROP TABLE IF EXISTS blocked_products;
CREATE TABLE blocked_products (
	product_id INTEGER PRIMARY KEY,
	moderator_id INTEGER NOT NULL,
	reason TEXT NOT NULL,
	created DATETIME NOT NULL DEFAULT (DATETIME('now')),
	FOREIGN KEY (product_id) REFERENCES products (id),
	FOREIGN KEY (moderator_id) REFERENCES users (id)
);

-- 3. DATOS DE PRUEBA
INSERT INTO roles (id, name) VALUES
(1, 'wanner'),
(2, 'moderator'),
(3, 'admin');
UPDATE SQLITE_SEQUENCE SET seq = 3 WHERE name = 'roles';

INSERT INTO categories (id, name) VALUES
(1, 'tecnologia'),
(2, 'esport'),
(3, 'joguines');
UPDATE SQLITE_SEQUENCE SET seq = 3 WHERE name = 'categories';

INSERT INTO users (id, name, email, password, role_id, avatar) VALUES
(1, 'Joan Admin', 'a@mir.cat', '', 3, 'no_image.png'),
(2, 'Anna Moderator', 'm@mir.cat', '', 2, 'no_image.png'),
(3, 'Elia Wanner', 'w1@mir.cat', '', 1, 'no_image.png'),
(4, 'Mark Wanner', 'w2@mir.cat', '', 1, 'no_image.png');
UPDATE SQLITE_SEQUENCE SET seq = 4 WHERE name = 'users';

-- password patata per tothom
UPDATE users SET password = 'scrypt:32768:8:1$xk4ubnVkAbwiOa5r$f08dd35de67321301b990eb0fdb6051196a0dc15c5fb2ab0ab2a48e5c2d8d7bafaaf15415b2bd1219011b8db949218a0aa9cbaf6a1e7cc04cc9b919d93d7dbe4';

INSERT INTO products (id, title, description, photo, price, category_id, seller_id) VALUES
(1, 'Telèfon mèbil', 'Un telèfon intel·ligent última generació.', 'no_image.png', 599.99, 1, 3),
(2, 'Samarreta', 'Una samarreta de cotó de color blau.', 'no_image.png', 19.99, 2, 4),
(3, 'Ninot de peluix', 'Un ninot de peluix suau.', 'no_image.png', 9.99, 3, 3);
UPDATE SQLITE_SEQUENCE SET seq = 3 WHERE name = 'products';

-- 4. AÑADIR VERIFICACIÓN Y TOKEN (Actualización de tabla USERS)
ALTER TABLE users ADD COLUMN verified INTEGER NOT NULL DEFAULT FALSE;
ALTER TABLE users ADD COLUMN email_token TEXT DEFAULT NULL;
UPDATE users SET verified=TRUE;

-- 5. AÑADIR ESTADO (Actualización de tabla PRODUCTS)
ALTER TABLE products ADD COLUMN status TEXT NOT NULL DEFAULT 'Como nuevo' CHECK (status IN ('Como nuevo', 'Bastante bien', 'Utilizado', 'Muy desgastado'));

-- 6. AÑADIR TIPO USUARIO (Actualización de tabla USERS)
ALTER TABLE users ADD COLUMN type TEXT NULL DEFAULT NULL CHECK (type IN ('Amateur', 'Profesional'));