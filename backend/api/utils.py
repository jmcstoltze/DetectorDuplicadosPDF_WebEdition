import hashlib
import tempfile
import os
import fitz  # PyMuPDF
from PIL import Image
import io
import numpy as np
from collections import defaultdict

def calcular_hash_archivo(archivo):
    """Calcula SHA-256 de un archivo"""
    sha256_hash = hashlib.sha256()
    for chunk in archivo.chunks():
        sha256_hash.update(chunk)
    return sha256_hash.hexdigest()

def imagen_normalizada(pixmap):
    """Convierte pixmap a imagen normalizada para comparación robusta"""
    img_data = pixmap.tobytes("png")
    img = Image.open(io.BytesIO(img_data))
    img_gray = img.convert('L')
    img_resized = img_gray.resize((200, 200), Image.Resampling.LANCZOS)
    img_array = np.array(img_resized)
    umbral = np.mean(img_array)
    img_binary = (img_array > umbral).astype(np.uint8) * 255
    return Image.fromarray(img_binary)

def comparar_imagenes(img1_pil, img2_pil):
    """Compara dos imágenes y devuelve porcentaje de similitud"""
    arr1 = np.array(img1_pil)
    arr2 = np.array(img2_pil)
    diff_pixels = np.sum(arr1 != arr2)
    total_pixels = arr1.size
    similitud = (1 - diff_pixels / total_pixels) * 100
    return similitud

def analizar_pdf(archivo, umbral_similitud=98):
    """Analiza PDF en busca de páginas duplicadas"""
    # Guardar archivo temporalmente
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
        for chunk in archivo.chunks():
            tmp_file.write(chunk)
        tmp_path = tmp_file.name
    
    try:
        doc = fitz.open(tmp_path)
        imagenes_normalizadas = {}
        
        # Normalizar cada página
        for num_pagina in range(len(doc)):
            pagina = doc.load_page(num_pagina)
            pix = pagina.get_pixmap(dpi=150)
            img_norm = imagen_normalizada(pix)
            imagenes_normalizadas[num_pagina + 1] = img_norm
        
        doc.close()
        
        # Encontrar duplicados
        paginas_repetidas = defaultdict(list)
        paginas_procesadas = set()
        paginas_unicas = []  # Lista de tuplas (página, similitud)
        
        paginas = list(imagenes_normalizadas.keys())
        
        for i, pag1 in enumerate(paginas):
            if pag1 in paginas_procesadas:
                continue
            
            img1 = imagenes_normalizadas[pag1]
            duplicados = [pag1]
            
            for pag2 in paginas[i+1:]:
                if pag2 in paginas_procesadas:
                    continue
                
                img2 = imagenes_normalizadas[pag2]
                similitud = comparar_imagenes(img1, img2)
                
                if similitud >= umbral_similitud:
                    duplicados.append(pag2)
                    paginas_procesadas.add(pag2)
            
            if len(duplicados) > 1:
                duplicados.sort()
                paginas_repetidas[pag1] = duplicados
                paginas_procesadas.add(pag1)
                # Guardar como tupla (página, similitud)
                paginas_unicas.append((duplicados[0], similitud))
            elif pag1 not in paginas_procesadas:
                paginas_unicas.append((pag1, 100))
                paginas_procesadas.add(pag1)
        
        # Generar reporte
        total_paginas = len(imagenes_normalizadas)
        total_duplicados = sum(len(v)-1 for v in paginas_repetidas.values())
        
        reporte_texto = f"""RESULTADOS DEL ANÁLISIS DE DUPLICADOS
{'='*60}

Total de páginas analizadas: {total_paginas}
Páginas únicas: {len(paginas_unicas)}
Páginas duplicadas: {total_duplicados}

"""
        
        if paginas_repetidas:
            reporte_texto += "Páginas duplicadas encontradas:\n"
            for pag_principal, lista in paginas_repetidas.items():
                # Mostrar la lista correctamente formateada
                reporte_texto += f"  • Páginas: {lista}\n"
                reporte_texto += f"    → Conservar: página {lista[0]}\n"
                reporte_texto += f"    → Eliminar: páginas {lista[1:]}\n\n"
        else:
            reporte_texto += "✅ NO se encontraron páginas duplicadas.\n"
        
        reporte_texto += f"{'='*60}\n"
        # Generar lista de páginas a conservar (solo los números)
        paginas_conservar = [str(pag) for pag, _ in paginas_unicas]
        reporte_texto += "Páginas a conservar: " + ", ".join(sorted(paginas_conservar))
        
        # Generar lista de páginas a eliminar
        paginas_eliminar = []
        for lista in paginas_repetidas.values():
            paginas_eliminar.extend([str(pag) for pag in lista[1:]])
        
        if paginas_eliminar:
            reporte_texto += f"\n\nPáginas a eliminar: {', '.join(sorted(paginas_eliminar))}"
            reporte_texto += f"\n\n💡 RECOMENDACIÓN: Eliminar {len(paginas_eliminar)} página(s) duplicada(s)"
        
        return {
            'total_paginas': total_paginas,
            'paginas_unicas': len(paginas_unicas),
            'paginas_duplicadas': total_duplicados,
            'resultado_texto': reporte_texto,
            'paginas_repetidas': dict(paginas_repetidas),
            'paginas_a_eliminar': paginas_eliminar  # Añadido para el frontend
        }
        
    finally:
        # Limpiar archivo temporal
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)