from django.urls import path
from . import views

urlpatterns = [
    path('analizar/', views.AnalizarPDFView.as_view(), name='analizar'),
    path('historial/', views.HistorialView.as_view(), name='historial'),
]