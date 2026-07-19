import json
from datetime import timedelta
from django.shortcuts import render
from django.views.generic import TemplateView, ListView
from django.db.models import Count, Q
from django.utils import timezone
from catalogo.models import Libro, Ejemplar, Categoria, Autor, Editorial
from prestamos.models import Prestamo, Devolucion, Multa
from django.contrib.auth.models import User
from usuarios.models import Perfil
from usuarios.mixins import PersonalAutorizadoMixin


class DashboardView(PersonalAutorizadoMixin, TemplateView):
    template_name = 'reportes/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        hoy = timezone.now().date()

        # Métricas generales del dashboard (Paso 12)
        total_libros = Libro.objects.count()
        total_ejemplares = Ejemplar.objects.count()
        ejemplares_disponibles = Ejemplar.objects.filter(estado='disponible').count()
        prestamos_activos = Prestamo.objects.filter(estado='activo').count()
        prestamos_vencidos = Prestamo.objects.filter(estado='activo', fecha_limite__lt=hoy).count()
        usuarios_registrados = User.objects.count()
        multas_pendientes_count = Multa.objects.filter(pagada=False).count()
        monto_multas_pendientes = sum(m.monto_total for m in Multa.objects.filter(pagada=False))

        context.update({
            'total_libros': total_libros,
            'total_ejemplares': total_ejemplares,
            'ejemplares_disponibles': ejemplares_disponibles,
            'prestamos_activos': prestamos_activos,
            'prestamos_vencidos': prestamos_vencidos,
            'usuarios_registrados': usuarios_registrados,
            'multas_pendientes_count': multas_pendientes_count,
            'monto_multas_pendientes': monto_multas_pendientes,
        })

        # 1. Gráfico de Préstamos por Mes (últimos 6 meses)
        meses_labels = []
        meses_data = []
        for i in range(5, -1, -1):
            fecha_ref = hoy.replace(day=1) - timedelta(days=i*30)
            año = fecha_ref.year
            mes = fecha_ref.month
            nombre_mes = fecha_ref.strftime('%b %Y')
            total_mes = Prestamo.objects.filter(fecha_prestamo__year=año, fecha_prestamo__month=mes).count()
            meses_labels.append(nombre_mes)
            meses_data.append(total_mes)

        # 2. Top Libros más prestados
        top_libros_qs = Libro.objects.annotate(total_p=Count('ejemplares__prestamos')).order_by('-total_p')[:6]
        libros_labels = [l.titulo[:25] + ('...' if len(l.titulo) > 25 else '') for l in top_libros_qs]
        libros_data = [l.total_p for l in top_libros_qs]

        # 3. Categorías más solicitadas
        top_cats_qs = Categoria.objects.annotate(total_p=Count('libros__ejemplares__prestamos')).order_by('-total_p')[:6]
        cats_labels = [c.nombre for c in top_cats_qs]
        cats_data = [c.total_p for c in top_cats_qs]

        # 4. Usuarios con más préstamos
        top_users_qs = User.objects.annotate(total_p=Count('prestamos')).order_by('-total_p')[:5]
        users_labels = [u.get_full_name() or u.username for u in top_users_qs]
        users_data = [u.total_p for u in top_users_qs]

        # 5. Estado de Ejemplares (Doughnut)
        estados_qs = Ejemplar.objects.values('estado').annotate(total=Count('id'))
        estados_dict = {item['estado']: item['total'] for item in estados_qs}
        estados_labels = ['Disponibles', 'Prestados', 'Mantenimiento', 'Perdidos']
        estados_data = [
            estados_dict.get('disponible', 0),
            estados_dict.get('prestado', 0),
            estados_dict.get('mantenimiento', 0),
            estados_dict.get('perdido', 0)
        ]

        # Pasar como JSON para Chart.js
        context['chart_meses_labels'] = json.dumps(meses_labels)
        context['chart_meses_data'] = json.dumps(meses_data)
        context['chart_libros_labels'] = json.dumps(libros_labels)
        context['chart_libros_data'] = json.dumps(libros_data)
        context['chart_cats_labels'] = json.dumps(cats_labels)
        context['chart_cats_data'] = json.dumps(cats_data)
        context['chart_users_labels'] = json.dumps(users_labels)
        context['chart_users_data'] = json.dumps(users_data)
        context['chart_estados_labels'] = json.dumps(estados_labels)
        context['chart_estados_data'] = json.dumps(estados_data)

        # Últimos préstamos y devoluciones recientes para la tabla del dashboard
        context['prestamos_recientes'] = Prestamo.objects.select_related('ejemplar__libro', 'usuario').order_by('-fecha_prestamo')[:6]
        context['devoluciones_recientes'] = Devolucion.objects.select_related('prestamo__ejemplar__libro', 'prestamo__usuario').order_by('-fecha_devolucion')[:6]

        return context


class ReporteCirculacionView(PersonalAutorizadoMixin, ListView):
    model = Prestamo
    template_name = 'reportes/reporte_circulacion.html'
    context_object_name = 'prestamos'
    paginate_by = 20

    def get_queryset(self):
        qs = Prestamo.objects.select_related('ejemplar__libro', 'usuario__perfil').order_by('-fecha_prestamo')
        f_inicio = self.request.GET.get('fecha_inicio')
        f_fin = self.request.GET.get('fecha_fin')
        estado = self.request.GET.get('estado')
        if f_inicio:
            qs = qs.filter(fecha_prestamo__gte=f_inicio)
        if f_fin:
            qs = qs.filter(fecha_prestamo__lte=f_fin)
        if estado:
            if estado == 'vencido':
                qs = qs.filter(estado='activo', fecha_limite__lt=timezone.now().date())
            else:
                qs = qs.filter(estado=estado)
        return qs


class ReporteMorosidadView(PersonalAutorizadoMixin, TemplateView):
    template_name = 'reportes/reporte_morosidad.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        hoy = timezone.now().date()
        # Préstamos activos vencidos
        context['prestamos_vencidos'] = Prestamo.objects.select_related('ejemplar__libro', 'usuario__perfil').filter(
            estado='activo', fecha_limite__lt=hoy
        ).order_by('fecha_limite')
        # Multas impagas
        context['multas_pendientes'] = Multa.objects.select_related('devolucion__prestamo__usuario', 'devolucion__prestamo__ejemplar__libro').filter(
            pagada=False
        ).order_by('-devolucion__fecha_devolucion')
        # Lectores bloqueados
        context['lectores_bloqueados'] = Perfil.objects.select_related('user').filter(bloqueado=True)
        return context


class ReporteInventarioView(PersonalAutorizadoMixin, ListView):
    model = Libro
    template_name = 'reportes/reporte_inventario.html'
    context_object_name = 'libros'
    paginate_by = 15

    def get_queryset(self):
        qs = Libro.objects.select_related('editorial').prefetch_related('categorias', 'ejemplares').annotate(
            total_disponibles=Count('ejemplares', filter=Q(ejemplares__estado='disponible')),
            total_prestados=Count('ejemplares', filter=Q(ejemplares__estado='prestado'))
        ).order_by('titulo')
        cat_id = self.request.GET.get('categoria')
        q = self.request.GET.get('q')
        if cat_id:
            qs = qs.filter(categorias__id=cat_id)
        if q:
            qs = qs.filter(Q(titulo__icontains=q) | Q(isbn__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categorias'] = Categoria.objects.all().order_by('nombre')
        return context


class BusquedaGlobalView(TemplateView):
    template_name = 'reportes/busqueda_avanzada.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        q = self.request.GET.get('q', '').strip()
        filtro = self.request.GET.get('filtro', '').strip()
        hoy = timezone.now().date()

        context['q'] = q
        context['filtro'] = filtro

        # Si hay término de búsqueda 'q', buscamos simultáneamente en las entidades
        if q:
            context['libros_res'] = Libro.objects.filter(Q(titulo__icontains=q) | Q(isbn__icontains=q)).distinct()[:10]
            context['autores_res'] = Autor.objects.filter(Q(nombre__icontains=q) | Q(apellido__icontains=q)).distinct()[:10]
            context['ejemplares_res'] = Ejemplar.objects.select_related('libro').filter(
                Q(codigo__icontains=q) | Q(libro__titulo__icontains=q)
            ).distinct()[:10]
            context['usuarios_res'] = User.objects.select_related('perfil').filter(
                Q(username__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(perfil__dni__icontains=q)
            ).distinct()[:10]
            context['prestamos_res'] = Prestamo.objects.select_related('ejemplar__libro', 'usuario').filter(
                Q(ejemplar__codigo__icontains=q) | Q(ejemplar__libro__titulo__icontains=q) | Q(usuario__username__icontains=q)
            ).distinct()[:10]

        # Si hay filtro rápido de los recomendados en Paso 13
        if filtro == 'disponibles':
            context['libros_filtro'] = Libro.objects.filter(ejemplares__estado='disponible').distinct()
        elif filtro == 'prestados':
            context['ejemplares_filtro'] = Ejemplar.objects.select_related('libro').filter(estado='prestado')
        elif filtro == 'activos':
            context['prestamos_filtro'] = Prestamo.objects.select_related('ejemplar__libro', 'usuario').filter(estado='activo')
        elif filtro == 'vencidos':
            context['prestamos_filtro'] = Prestamo.objects.select_related('ejemplar__libro', 'usuario').filter(estado='activo', fecha_limite__lt=hoy)
        elif filtro == 'morosos':
            context['multas_filtro'] = Multa.objects.select_related('devolucion__prestamo__usuario', 'devolucion__prestamo__ejemplar__libro').filter(pagada=False)
        elif filtro == 'bloqueados':
            context['usuarios_filtro'] = Perfil.objects.select_related('user').filter(bloqueado=True)

        return context
