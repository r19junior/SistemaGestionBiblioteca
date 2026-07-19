from django.urls import path
from . import views

urlpatterns = [
    path('', views.PrestamoListView.as_view(), name='prestamo_list'),
    path('nuevo/', views.PrestamoCreateView.as_view(), name='prestamo_create'),
    path('detalle/<int:pk>/', views.PrestamoDetailView.as_view(), name='prestamo_detail'),
    path('devolucion/<int:prestamo_id>/', views.DevolucionCreateView.as_view(), name='devolucion_create'),
    path('multas/', views.MultaListView.as_view(), name='multa_list'),
    path('multas/pagar/<int:multa_id>/', views.PagarMultaView.as_view(), name='pagar_multa'),
]
