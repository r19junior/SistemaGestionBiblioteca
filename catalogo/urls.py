from django.urls import path
from . import views

urlpatterns = [
    # Autores
    path('autores/', views.AutorListView.as_view(), name='autor_list'),
    path('autores/nuevo/', views.AutorCreateView.as_view(), name='autor_create'),
    path('autores/editar/<int:pk>/', views.AutorUpdateView.as_view(), name='autor_update'),
    path('autores/eliminar/<int:pk>/', views.AutorDeleteView.as_view(), name='autor_delete'),

    # Editoriales
    path('editoriales/', views.EditorialListView.as_view(), name='editorial_list'),
    path('editoriales/nueva/', views.EditorialCreateView.as_view(), name='editorial_create'),
    path('editoriales/editar/<int:pk>/', views.EditorialUpdateView.as_view(), name='editorial_update'),
    path('editoriales/eliminar/<int:pk>/', views.EditorialDeleteView.as_view(), name='editorial_delete'),

    # Categorías
    path('categorias/', views.CategoriaListView.as_view(), name='categoria_list'),
    path('categorias/nueva/', views.CategoriaCreateView.as_view(), name='categoria_create'),
    path('categorias/editar/<int:pk>/', views.CategoriaUpdateView.as_view(), name='categoria_update'),
    path('categorias/eliminar/<int:pk>/', views.CategoriaDeleteView.as_view(), name='categoria_delete'),

    # Libros
    path('libros/', views.LibroListView.as_view(), name='libro_list'),
    path('libros/nuevo/', views.LibroCreateView.as_view(), name='libro_create'),
    path('libros/detalle/<int:pk>/', views.LibroDetailView.as_view(), name='libro_detail'),
    path('libros/editar/<int:pk>/', views.LibroUpdateView.as_view(), name='libro_update'),
    path('libros/eliminar/<int:pk>/', views.LibroDeleteView.as_view(), name='libro_delete'),

    # Ejemplares
    path('ejemplares/', views.EjemplarListView.as_view(), name='ejemplar_list'),
    path('ejemplares/nuevo/', views.EjemplarCreateView.as_view(), name='ejemplar_create'),
    path('ejemplares/editar/<int:pk>/', views.EjemplarUpdateView.as_view(), name='ejemplar_update'),
    path('ejemplares/eliminar/<int:pk>/', views.EjemplarDeleteView.as_view(), name='ejemplar_delete'),
]
