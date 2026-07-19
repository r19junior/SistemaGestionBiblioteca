from django.db import models


class Autor(models.Model):
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.nombre} {self.apellido}"

    class Meta:
        verbose_name = "Autor"
        verbose_name_plural = "Autores"
        ordering = ["apellido", "nombre"]


class Editorial(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    pais = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Editorial"
        verbose_name_plural = "Editoriales"
        ordering = ["nombre"]


class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"
        ordering = ["nombre"]


class Libro(models.Model):
    titulo = models.CharField(max_length=200)
    isbn = models.CharField(max_length=20, unique=True)
    autores = models.ManyToManyField(Autor, related_name="libros")
    categorias = models.ManyToManyField(Categoria, related_name="libros")
    editorial = models.ForeignKey(
        Editorial,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="libros",
    )
    anio_publicacion = models.PositiveIntegerField(verbose_name="Año de publicación")
    descripcion = models.TextField(blank=True, verbose_name="Descripción")

    def __str__(self):
        return self.titulo

    class Meta:
        verbose_name = "Libro"
        verbose_name_plural = "Libros"
        ordering = ["titulo"]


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
    codigo = models.CharField(max_length=30, unique=True, verbose_name="Código del ejemplar")
    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default="disponible",
    )

    def __str__(self):
        return f"{self.codigo} - {self.libro.titulo}"

    class Meta:
        verbose_name = "Ejemplar"
        verbose_name_plural = "Ejemplares"
        ordering = ["codigo"]

