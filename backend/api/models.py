from django.db import models

class Reporte(models.Model):
    nombre_archivo = models.CharField(max_length=255)
    hash_sha256 = models.CharField(max_length=64, unique=True)
    total_paginas = models.IntegerField()
    paginas_unicas = models.IntegerField()
    paginas_duplicadas = models.IntegerField()
    resultado_texto = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.nombre_archivo} - {self.created_at}"