from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Reporte
from .serializers import ReporteSerializer
from .utils import calcular_hash_archivo, analizar_pdf

class AnalizarPDFView(APIView):
    def post(self, request):
        if 'pdf' not in request.FILES:
            return Response(
                {'error': 'No se encontró archivo PDF'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        pdf_file = request.FILES['pdf']
        
        # Validar extensión
        if not pdf_file.name.endswith('.pdf'):
            return Response(
                {'error': 'El archivo debe ser PDF'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Calcular hash
        hash_archivo = calcular_hash_archivo(pdf_file)
        
        # Verificar si ya existe
        try:
            reporte_existente = Reporte.objects.get(hash_sha256=hash_archivo)
            serializer = ReporteSerializer(reporte_existente)
            return Response({
                'mensaje': 'Este PDF ya fue analizado anteriormente',
                'reporte': serializer.data,
                'cache': True
            })
        except Reporte.DoesNotExist:
            pass
        
        # Resetear puntero del archivo
        pdf_file.seek(0)
        
        # Analizar PDF
        try:
            resultado = analizar_pdf(pdf_file)
        except Exception as e:
            return Response(
                {'error': f'Error al analizar PDF: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Guardar en BD
        reporte = Reporte.objects.create(
            nombre_archivo=pdf_file.name,
            hash_sha256=hash_archivo,
            total_paginas=resultado['total_paginas'],
            paginas_unicas=resultado['paginas_unicas'],
            paginas_duplicadas=resultado['paginas_duplicadas'],
            resultado_texto=resultado['resultado_texto']
        )
        
        serializer = ReporteSerializer(reporte)
        return Response({
            'mensaje': 'Análisis completado',
            'reporte': serializer.data,
            'cache': False
        })

class HistorialView(APIView):
    def get(self, request):
        reportes = Reporte.objects.all()[:50]
        serializer = ReporteSerializer(reportes, many=True)
        return Response(serializer.data)