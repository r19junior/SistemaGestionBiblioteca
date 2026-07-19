from django.urls import path
from . import views

urlpatterns = [
    path('', views.UsuarioListView.as_view(), name='usuario_list'),
    path('nuevo/', views.UsuarioCreateView.as_view(), name='usuario_create'),
    path('detalle/<int:pk>/', views.UsuarioDetailView.as_view(), name='usuario_detail'),
    path('editar/<int:pk>/', views.UsuarioUpdateView.as_view(), name='usuario_update'),
    path('eliminar/<int:pk>/', views.UsuarioDeleteView.as_view(), name='usuario_delete'),
]
