from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.DashboardView.as_view(), name='reportes_dashboard'),
    path('circulacion/', views.ReporteCirculacionView.as_view(), name='reporte_circulacion'),
    path('morosidad/', views.ReporteMorosidadView.as_view(), name='reporte_morosidad'),
    path('inventario/', views.ReporteInventarioView.as_view(), name='reporte_inventario'),
    path('buscar/', views.BusquedaGlobalView.as_view(), name='busqueda_global'),
]
