# Delidetalles 🎂

Sistema de ecommerce para pastelería con portal de cliente y panel de administración.
Los clientes pueden registrarse, ver el catálogo, agregar productos al carrito, hacer pedidos y consultar su historial. Los administradores gestionan productos, pedidos y clientes desde el panel.

---

## Stack Tecnológico

| Componente | Tecnología |
|---|---|
| Backend | Django 6 |
| Base de datos | PostgreSQL (Docker) / SQLite (desarrollo local) |
| Frontend | Django Templates + Tailwind CSS v3 |
| Interactividad | HTMX (sin recargar página) |
| Servidor | Gunicorn |
| Contenedores | Docker + Docker Compose |

---

## Estructura del Proyecto

```
app-Delidetalles/
├── config/                    # Configuración principal del proyecto Django
│   ├── settings.py           # Apps instaladas, base de datos, AUTH_USER_MODEL
│   ├── urls.py               # Rutas raíz (include de cada app + sitemap)
│   └── sitemaps.py           # Generación del sitemap.xml para SEO
│
├── accounts/                  # MÓDULO DE USUARIOS
│   ├── models.py             # Custom User (email, name, phone, roles)
│   ├── views.py              # Registro, Login (con rate limiting), Perfil
│   ├── forms.py              # Formularios de registro e inicio de sesión
│   └── urls.py               # /register/, /login/, /logout/, /profile/
│
├── products/                  # MÓDULO DE PRODUCTOS
│   ├── models.py             # Category (nombre, slug) y Product (precio, imagen, stock)
│   ├── views.py              # Listado con filtro por categoría + Detalle
│   ├── admin.py              # Configuración del panel admin para productos
│   ├── urls.py               # /products/, /products/<slug>/
│   └── management/seed_data  # Comando para poblar datos de ejemplo
│
├── cart/                      # MÓDULO DE CARRITO
│   ├── models.py             # Cart (1:1 con usuario) y CartItem (producto + cantidad)
│   ├── views.py              # Ver carrito, agregar, actualizar cantidad, eliminar
│   └── urls.py               # /cart/, /cart/add/<id>/, /cart/remove/<id>/
│
├── orders/                    # MÓDULO DE PEDIDOS
│   ├── models.py             # Order (dirección, fecha, notas, estado) y OrderItem
│   ├── views.py              # Checkout, historial de pedidos, detalle
│   ├── admin.py              # Gestión de pedidos con cambio de estado
│   └── urls.py               # /checkout/, /orders/, /orders/<id>/
│
├── storefront/                # MÓDULO DE PORTADA
│   ├── views.py              # Home con productos destacados
│   └── urls.py               # /
│
├── templates/                 # PLANTILLAS (10 archivos)
│   ├── base.html             # Layout principal: nav, footer, SEO, Tailwind CDN
│   ├── accounts/             # register.html, login.html, profile.html
│   ├── products/             # product_list.html, product_detail.html
│   ├── cart/                 # cart.html
│   ├── orders/               # checkout.html, order_list.html, order_detail.html
│   └── storefront/           # home.html
│
├── static/                    # Archivos estáticos (CSS/JS personalizados)
├── media/                     # Imágenes subidas por usuarios (productos)
├── Dockerfile                 # Imagen Python 3.12-slim + Gunicorn
├── docker-compose.yml         # Django + PostgreSQL 16
├── entrypoint.sh             # Espera DB, migra, inicia servidor
└── requirements.txt           # Dependencias Python
```

---

## Apps Explicadas

### accounts — Usuarios y Autenticación

Modelo `User` personalizado que usa **email como identificador de login** (sin username). Cada usuario tiene:

- `email` — único, usado para iniciar sesión
- `name` — nombre completo
- `phone` — teléfono opcional
- `is_customer` — puede comprar en el portal (default: True)
- `is_employee` — acceso operativo
- `is_admin` — permisos de administración

**Vistas:**
- `/accounts/register/` — formulario de registro. Al crearse, el usuario queda como `is_customer=True`.
- `/accounts/login/` — inicio de sesión con email + contraseña. Tiene **rate limiting** (5 intentos por minuto por IP) para prevenir ataques de fuerza bruta.
- `/accounts/profile/` — datos del perfil del usuario autenticado. Enlace a "Mis Pedidos" y "Cerrar Sesión".

### products — Catálogo de Productos

Dos modelos:

- **Category** — nombre (Tortas, Canapés, Cupcakes, Postres) y slug para URL amigable. Manejable desde el admin.
- **Product** — nombre, slug, descripción, precio, imagen, categoría (FK), disponible (bool).

**Vistas:**
- `/products/` — grid de productos. Filtra por categoría vía query param (`?category=tortas`). Muestra imagen, nombre, precio y botón "Ver detalle".
- `/products/<slug>/` — detalle completo: imagen grande, categoría, nombre, descripción, precio, disponibilidad y botón "Agregar al Carrito".

### cart — Carrito de Compras

- **Cart** — vinculado 1:1 al usuario. Se crea automáticamente al agregar el primer producto.
- **CartItem** — producto + cantidad. Calcula subtotal automáticamente.

**Vistas (requieren login):**
- `/cart/` — tabla con productos, precios unitarios, input de cantidad, subtotales. Total calculado al pie. Botón "Ir a Pagar".
- Agregar producto — POST desde detalle de producto. Si ya existe, incrementa cantidad.
- Actualizar cantidad — input numérico + botón "Actualizar". Si se pone 0, elimina el item.
- Eliminar — remueve el producto del carrito.

### orders — Pedidos

- **Order** — usuario, dirección, fecha de entrega, notas, estado ( Pendiente → Confirmado → En preparación → Enviado → Entregado), total calculado.
- **OrderItem** — snapshot del producto (nombre, precio, cantidad) al momento de la compra.

**Vistas (requieren login):**
- `/checkout/` — resumen del carrito + formulario con dirección, fecha entrega y notas. Al confirmar, crea la orden, copia los items del carrito y vacía el carrito.
- `/orders/` — lista de pedidos del usuario. Cada pedido muestra ID, fecha, estado (con color según estado) y total.
- `/orders/<id>/` — detalle completo: estado, dirección, fecha, productos comprados, subtotales y total.

**Admin:** desde `/admin/` se pueden ver todos los pedidos, filtrar por estado y cambiar el estado (ej: de "Pendiente" a "Confirmado").

### storefront — Portada

- `/` — hero section con llamado a la acción + grid de hasta 8 productos destacados.

---

## Roles del Sistema

| Rol | Acceso | Permisos |
|---|---|---|
| Administrador | `/admin/` | CRUD completo: productos, pedidos, usuarios, categorías |
| Empleado | `/admin/` (limitado) | Gestión operativa de pedidos |
| Cliente | Portal web | Registrar, comprar, ver sus pedidos |

---

## Flujo de Compra (Cliente)

```
1. Registro → accounts/register/
2. Login → accounts/login/
3. Explora productos → products/
4. Filtra por categoría → products/?category=tortas
5. Ve detalle → products/torta-de-chocolate/
6. Agrega al carrito → POST /cart/add/<id>/
7. Revisa carrito → /cart/
8. Modifica cantidades → POST /cart/update/<item_id>/
9. Va a pagar → /checkout/
10. Ingresa dirección y fecha → submit
11. Pedido creado (estado: Pendiente)
12. Admin cambia estados → /admin/
13. Cliente consulta → /orders/ y /orders/<id>/
```

---

## Guía Paso a Paso para Iniciar

### Primera vez (configuración inicial)

```bash
# 1. Clonar el repositorio
git clone <repo-url>
cd app-Delidetalles

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar migraciones (crea las tablas en la BD)
python manage.py migrate

# 4. Cargar datos de ejemplo (4 categorías + 10 productos)
python manage.py seed_data

# 5. Crear superusuario admin (se te pedirá email, nombre y contraseña)
python manage.py createsuperuser --email admin@ejemplo.com --name Admin

# 6. Iniciar servidor de desarrollo
python manage.py runserver
```

### Si ya configuraste antes (inicio normal)

```bash
# Si el puerto 8000 está ocupado, libéralo primero:
fuser -k 8000/tcp

# Luego inicia el servidor:
python manage.py runserver
```

> El servidor corre en `http://localhost:8000`

### Con Docker

```bash
docker compose up --build
```

> Con Docker se usa PostgreSQL. Sin Docker usa SQLite automáticamente.

---

## Acceso al Panel de Administración

1. Asegúrate de haber creado un superusuario (`createsuperuser`)
2. Inicia el servidor (`runserver`)
3. Abre en tu navegador: **http://localhost:8000/admin/**
4. Ingresa con el email y contraseña del superusuario

**Lo que puedes hacer desde el admin:**

| Sección | Descripción |
|---|---|
| Usuarios | Ver, crear, editar usuarios. Asignar roles (staff, admin, customer). |
| Categorías | Crear/editar categorías de productos (Tortas, Canapés, etc.). |
| Productos | CRUD completo: nombre, precio, imagen, categoría, disponibilidad. |
| Pedidos | Ver todos los pedidos, filtrar por estado, cambiar estado. |
| Grupos | Gestionar permisos por grupo (empleado, admin). |

---

## URLs del Sistema

| Ruta | Vista | Requiere Login |
|---|---|---|
| `/` | Home — portada con productos destacados | ❌ |
| `/products/` | Catálogo con filtro por categoría | ❌ |
| `/products/<slug>/` | Detalle del producto | ❌ |
| `/cart/` | Carrito de compras | ✅ |
| `/checkout/` | Formulario de pedido | ✅ |
| `/orders/` | Historial de pedidos | ✅ |
| `/orders/<id>/` | Detalle del pedido | ✅ |
| `/orders/<id>/receipt/` | Descargar comprobante | ✅ |
| `/accounts/register/` | Registro de cliente | ❌ |
| `/accounts/login/` | Inicio de sesión | ❌ |
| `/accounts/profile/` | Perfil del usuario | ✅ |
| `/admin/` | Panel de administración | ✅ (staff) |
| `/sitemap.xml` | Sitemap para SEO | ❌ |

---

## Comandos Útiles

```bash
# Crear superusuario
python manage.py createsuperuser

# Cargar datos de ejemplo
python manage.py seed_data

# Hacer migraciones (cuando cambias modelos)
python manage.py makemigrations
python manage.py migrate

# Recolectar archivos estáticos
python manage.py collectstatic

# Verificar el proyecto
python manage.py check

# Abrir consola interactiva de Django
python manage.py shell
```

---

## WhatsApp y Comprobantes

Al realizar un pedido, el sistema:

1. **Genera un comprobante** `.txt` en `media/receipts/pedido_<id>.txt` con todos los detalles del pedido.
2. **Descargable** desde la vista de detalle del pedido.
3. **Notificación WhatsApp** — imprime en consola el mensaje formateado, listo para integrar con una API de WhatsApp.

### Configurar número WhatsApp

Agrega en el archivo `.env`:

```env
WHATSAPP_NUMBER=+56912345678
```

Cuando el número esté configurado, cada nuevo pedido mostrará la notificación en consola con el formato listo para enviar. Cuando integres una API de WhatsApp (Twilio, Meta API, etc.), solo debes reemplazar el `print()` en `orders/utils.py` por la llamada real.

---

## Seguridad

- **Contraseñas**: hasheadas con PBKDF2 (default de Django)
- **CSRF**: protección en todos los formularios
- **Rate limiting**: máximo 5 intentos de login por minuto por IP
- **Validación**: formularios con validación nativa de Django
- **SQL Injection**: prevenido por ORM de Django

---

## Seed Data

El comando `seed_data` crea:

**Categorías:** Tortas, Canapés, Cupcakes, Postres

**Productos:**

| Producto | Categoría | Precio |
|---|---|---|
| Torta de Chocolate | Tortas | $25.000 |
| Torta de Vainilla | Tortas | $22.000 |
| Torta Tres Leches | Tortas | $28.000 |
| Canapé de Salmón | Canapés | $15.000 |
| Canapé de Jamón Serrano | Canapés | $12.000 |
| Cupcake de Vainilla | Cupcakes | $3.500 |
| Cupcake de Chocolate | Cupcakes | $3.500 |
| Cupcake Red Velvet | Cupcakes | $4.000 |
| Flan de Caramelo | Postres | $5.000 |
| Cheesecake de Frutilla | Postres | $7.000 |

---

## Solución de Problemas Comunes

### Error CSRF al enviar formularios (agregar al carrito, login)

```
Origin checking failed - https://localhost:8000 does not match any trusted origins.
```

**Causa:** Django 6 verifica el header `Origin` de la solicitud. Si accedes por `localhost`, `127.0.0.1`, o con HTTPS, el origen debe estar en `CSRF_TRUSTED_ORIGINS`.

**Solución:** Ya está configurado en `config/settings.py`. Si accedes por otro dominio o puerto, agrégalo:

```python
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:8000",
    "https://localhost:8000",
    "http://127.0.0.1:8000",
    "http://tudominio.com",
]
```

### 404 en /accounts/admin

El panel de administración está en **`/admin/`**, no en `/accounts/admin/`.

Accede directamente a: http://localhost:8000/admin/

### Puerto 8000 ocupado

```bash
fuser -k 8000/tcp
python manage.py runserver
```

---

## Posibles Mejoras Futuras

- Pagos online (Webpay, MercadoPago)
- Notificaciones por WhatsApp
- Cupones de descuento
- Productos favoritos
- Tracking de pedidos en tiempo real
- Reportes PDF
- App móvil
- Multi-sucursal

#Enlace git 
https://github.com/kandylorena/app-Delidetalles.git