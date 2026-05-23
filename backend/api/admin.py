from django.contrib import admin
from .models import Reporte

@admin.register(Reporte)
class ReporteAdmin(admin.ModelAdmin):
    list_display = ['nombre_archivo', 'total_paginas', 'paginas_duplicadas', 'created_at']
    search_fields = ['nombre_archivo']
    readonly_fields = ['hash_sha256', 'resultado_texto']