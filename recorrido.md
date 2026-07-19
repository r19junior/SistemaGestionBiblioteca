# Sistema de Gestión de Biblioteca

## Tecnologías recomendadas

- **Backend:** Python + Django 5.2 LTS
- **Base de datos inicial:** SQLite
- **Base de datos final:** PostgreSQL
- **Frontend:** HTML, CSS, JavaScript y Bootstrap
- **Gráficos:** Chart.js
- **Control de versiones:** Git y GitHub

---

# 1. Definir el alcance

Primero construiremos una versión funcional mínima, conocida como **MVP**.

La primera versión tendrá:

1. Inicio y cierre de sesión.
2. Roles de administrador, bibliotecario y lector.
3. Registro de autores.
4. Registro de categorías.
5. Registro de editoriales.
6. Registro de libros.
7. Registro de ejemplares físicos.
8. Registro de lectores.
9. Préstamos.
10. Devoluciones.
11. Préstamos vencidos.
12. Multas.
13. Panel principal con estadísticas.

Por ahora dejaremos fuera:

- Pagos en línea.
- Aplicación móvil.
- Inteligencia artificial.
- Escaneo con dispositivos externos.
- Notificaciones por WhatsApp.
- Arquitectura de microservicios.

Primero construiremos una base sólida.

---

# 2. Definir las reglas del sistema

Antes de programar, debemos establecer las reglas.

## Reglas iniciales

- Un libro puede tener varios ejemplares.
- Un ejemplar puede estar disponible, prestado, reservado, perdido o en mantenimiento.
- Un usuario puede tener un máximo de tres préstamos activos.
- Un préstamo puede durar siete días.
- Un ejemplar prestado no puede prestarse nuevamente.
- Una devolución tardía genera una multa.
- Solamente un bibliotecario o administrador puede registrar préstamos.
- El lector puede consultar sus préstamos.
- El administrador puede gestionar usuarios y roles.

Estas reglas después se convertirán en validaciones dentro del sistema.

---

# 3. Diseñar la base de datos

La parte más importante es diferenciar un **libro** de un **ejemplar**.

## Ejemplo

```text
Libro:
Cien años de soledad

Ejemplares:
EJ-0001
EJ-0002
EJ-0003
```

Los tres ejemplares pertenecen al mismo libro, pero cada uno tiene su propio estado.

## Tablas principales

```text
Usuario
Rol
Autor
Editorial
Categoria
Libro
Ejemplar
Prestamo
Devolucion
Multa
Reserva
```

## Relaciones principales

```text
Autor      1 ───── N Libro
Editorial  1 ───── N Libro
Categoria  N ───── N Libro
Libro      1 ───── N Ejemplar
Usuario    1 ───── N Prestamo
Ejemplar   1 ───── N Prestamo
Prestamo   1 ───── 0..1 Multa
```

## Estructura de un préstamo

```text
Prestamo
├── usuario
├── ejemplar
├── fecha_prestamo
├── fecha_limite
├── fecha_devolucion
├── estado
└── observaciones
```

---

# 4. Preparar el entorno

Necesitaremos instalar:

- Python.
- Visual Studio Code.
- Git.
- PostgreSQL.
- Extensión de Python para Visual Studio Code.

## Crear la carpeta del proyecto

```bash
mkdir sistema-biblioteca
cd sistema-biblioteca
```

## Crear el entorno virtual

En Windows:

```bash
python -m venv entorno
```

## Activar el entorno virtual

```bash
entorno\Scripts\activate
```

## Instalar Django

```bash
pip install django
```

## Guardar las dependencias

```bash
pip freeze > requirements.txt
```

## Crear el proyecto

```bash
django-admin startproject configuracion .
```

## Probar que funciona

```bash
python manage.py runserver
```

Abrir en el navegador:

```text
http://127.0.0.1:8000/
```

---

# 5. Organizar el proyecto por aplicaciones

No colocaremos todo en una sola aplicación.

## Crear las aplicaciones

```bash
python manage.py startapp usuarios
python manage.py startapp catalogo
python manage.py startapp prestamos
python manage.py startapp reportes
```

## Aplicación `usuarios`

```text
Inicio de sesión
Roles
Perfiles
Lectores
Bibliotecarios
Permisos
```

## Aplicación `catalogo`

```text
Autores
Editoriales
Categorías
Libros
Ejemplares
```

## Aplicación `prestamos`

```text
Préstamos
Devoluciones
Reservas
Multas
```

## Aplicación `reportes`

```text
Estadísticas
Libros más prestados
Usuarios con retrasos
Inventario
Préstamos vencidos
```

## Estructura aproximada

```text
sistema-biblioteca/
│
├── configuracion/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── usuarios/
├── catalogo/
├── prestamos/
├── reportes/
│
├── templates/
├── static/
│   ├── css/
│   ├── js/
│   └── img/
│
├── manage.py
├── requirements.txt
└── README.md
```

---

# 6. Crear los modelos

Este será el primer trabajo importante de programación.

## Orden recomendado

### Primero

```text
Autor
Editorial
Categoría
Libro
Ejemplar
```

### Después

```text
Usuario
Perfil
Rol
```

### Finalmente

```text
Préstamo
Devolución
Multa
Reserva
```

## Modelo inicial de autor, categoría y libro

```python
from django.db import models


class Autor(models.Model):
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.nombre} {self.apellido}"


class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nombre


class Libro(models.Model):
    titulo = models.CharField(max_length=200)
    isbn = models.CharField(max_length=20, unique=True)
    autores = models.ManyToManyField(Autor)
    categorias = models.ManyToManyField(Categoria)
    anio_publicacion = models.PositiveIntegerField()
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return self.titulo
```

## Modelo inicial de ejemplar

```python
class Ejemplar(models.Model):
    ESTADOS = [
        ("disponible", "Disponible"),
        ("prestado", "Prestado"),
        ("reservado", "Reservado"),
        ("mantenimiento", "En mantenimiento"),
        ("perdido", "Perdido"),
    ]

    libro = models.ForeignKey(
        Libro,
        on_delete=models.CASCADE,
        related_name="ejemplares",
    )

    codigo = models.CharField(max_length=30, unique=True)

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default="disponible",
    )

    def __str__(self):
        return f"{self.codigo} - {self.libro.titulo}"
```

---

# 7. Crear y ejecutar las migraciones

Después de crear los modelos:

```bash
python manage.py makemigrations
python manage.py migrate
```

## Crear el administrador

```bash
python manage.py createsuperuser
```

## Iniciar el servidor

```bash
python manage.py runserver
```

## Abrir el panel administrativo

```text
http://127.0.0.1:8000/admin/
```

En esta etapa ya podremos registrar libros, autores y ejemplares desde Django Admin.

---

# 8. Construir cada módulo CRUD

CRUD significa:

```text
Create  → Crear
Read    → Consultar
Update  → Editar
Delete  → Eliminar
```

## Orden recomendado

1. CRUD de autores.
2. CRUD de editoriales.
3. CRUD de categorías.
4. CRUD de libros.
5. CRUD de ejemplares.
6. CRUD de usuarios.
7. CRUD de préstamos.
8. Registro de devoluciones.

## Cada módulo necesitará

```text
Modelo
Formulario
Vista
URL
Plantilla HTML
Validaciones
```

---

# 9. Implementar préstamos

Este será el núcleo del sistema.

## Flujo del préstamo

```text
Seleccionar lector
        ↓
Buscar ejemplar
        ↓
Comprobar disponibilidad
        ↓
Comprobar límite de préstamos
        ↓
Registrar préstamo
        ↓
Calcular fecha límite
        ↓
Cambiar ejemplar a "Prestado"
```

La operación debe impedir que dos personas tomen el mismo ejemplar.

## Estados del préstamo

```text
Activo
Devuelto
Vencido
Perdido
Cancelado
```

---

# 10. Implementar devoluciones

## Flujo de devolución

```text
Buscar préstamo activo
        ↓
Registrar fecha de devolución
        ↓
Comprobar retraso
        ↓
Calcular multa
        ↓
Cambiar préstamo a "Devuelto"
        ↓
Cambiar ejemplar a "Disponible"
```

## Ejemplo de cálculo de multa

```text
Fecha límite:      10 de agosto
Fecha devolución: 13 de agosto
Retraso:           3 días
Multa diaria:      S/ 1.00
Multa total:       S/ 3.00
```

---

# 11. Crear la interfaz visual

Cuando la lógica funcione, construiremos el diseño.

## Pantallas principales

```text
Inicio de sesión
Panel principal
Lista de libros
Formulario de libro
Detalle de libro
Lista de ejemplares
Lista de usuarios
Nuevo préstamo
Registrar devolución
Préstamos vencidos
Multas
Reportes
```

## Panel lateral

```text
Inicio

Catálogo
├── Libros
├── Autores
├── Categorías
└── Ejemplares

Circulación
├── Préstamos
├── Devoluciones
├── Reservas
└── Multas

Usuarios
Reportes
Configuración
Cerrar sesión
```

---

# 12. Crear el dashboard

El panel principal mostrará:

```text
Total de libros
Total de ejemplares
Ejemplares disponibles
Préstamos activos
Préstamos vencidos
Usuarios registrados
Multas pendientes
```

## Gráficos recomendados

- Préstamos por mes.
- Libros más prestados.
- Categorías más solicitadas.
- Usuarios con más préstamos.
- Cantidad de devoluciones tardías.

---

# 13. Agregar búsqueda y filtros

## Búsquedas

El sistema deberá permitir buscar por:

```text
Título
ISBN
Autor
Categoría
Código del ejemplar
Nombre del usuario
Documento del usuario
Estado del préstamo
```

## Filtros

```text
Libros disponibles
Ejemplares prestados
Préstamos activos
Préstamos vencidos
Multas pendientes
Usuarios bloqueados
```

---

# 14. Configurar permisos

## Administrador

```text
Gestionar usuarios
Gestionar roles
Gestionar libros
Gestionar préstamos
Ver reportes
Cambiar configuraciones
```

## Bibliotecario

```text
Gestionar catálogo
Registrar préstamos
Registrar devoluciones
Gestionar reservas
Consultar multas
```

## Lector

```text
Consultar catálogo
Consultar disponibilidad
Ver sus préstamos
Ver sus multas
Realizar reservas
```

---

# 15. Realizar pruebas

Debemos verificar al menos estos casos:

1. No prestar un ejemplar que ya está prestado.
2. No prestar a un usuario bloqueado.
3. No superar el máximo de préstamos.
4. Registrar correctamente una devolución.
5. Calcular correctamente los días de retraso.
6. Generar una multa.
7. Liberar el ejemplar al devolverlo.
8. Evitar ISBN duplicados.
9. Evitar códigos de ejemplar duplicados.
10. Restringir páginas según el rol.

---

# 16. Cambiar a PostgreSQL

Durante el inicio podemos usar SQLite porque es más sencillo.

Cuando el sistema base funcione, instalaremos:

```bash
pip install psycopg
```

Luego configuraremos PostgreSQL en `settings.py`.

No es recomendable comenzar directamente con PostgreSQL si todavía estamos aprendiendo la estructura de Django. Primero debemos hacer funcionar los módulos con SQLite.

---

# 17. Documentación y GitHub

El repositorio debe incluir:

```text
README.md
requirements.txt
.gitignore
Capturas del sistema
Diagrama de base de datos
Manual de instalación
Manual de usuario
Credenciales de prueba
```

## Commits recomendados

```bash
git commit -m "Crear proyecto base de Django"
git commit -m "Agregar modelos del catálogo"
git commit -m "Agregar gestión de ejemplares"
git commit -m "Implementar préstamos"
git commit -m "Implementar devoluciones y multas"
git commit -m "Agregar dashboard y reportes"
```

---

# Orden exacto de desarrollo

```text
1. Crear el proyecto Django
2. Configurar carpetas y aplicaciones
3. Crear modelos del catálogo
4. Configurar Django Admin
5. Crear CRUD de autores y categorías
6. Crear CRUD de libros
7. Crear CRUD de ejemplares
8. Crear usuarios y roles
9. Implementar préstamos
10. Implementar devoluciones
11. Implementar multas
12. Crear dashboard
13. Agregar búsquedas y filtros
14. Aplicar permisos
15. Realizar pruebas
16. Cambiar a PostgreSQL
17. Documentar y publicar
```

---

# Primer objetivo concreto

El primer avance debe terminar con lo siguiente:

```text
✓ Proyecto Django creado
✓ Aplicaciones organizadas
✓ Base de datos inicial
✓ Administrador creado
✓ Autores registrados
✓ Categorías registradas
✓ Libros registrados
✓ Ejemplares registrados
```

El punto correcto para comenzar es la **creación e instalación completa del proyecto Django** y luego el desarrollo del módulo `catalogo`.
