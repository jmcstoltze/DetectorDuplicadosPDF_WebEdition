import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import './App.css';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

function App() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [resultado, setResultado] = useState(null);
  const [error, setError] = useState(null);
  const [historial, setHistorial] = useState([]);
  const [dragActive, setDragActive] = useState(false);

  const cargarHistorial = useCallback(async () => {
    try {
      const response = await axios.get(`${API_URL}/historial/`);
      setHistorial(response.data);
    } catch (err) {
      console.error('Error cargando historial:', err);
    }
  }, []);

  useEffect(() => {
    cargarHistorial();
  }, [cargarHistorial]);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      if (file.type === 'application/pdf') {
        setFile(file);
        setError(null);
        setResultado(null);
      } else {
        setError('Por favor, sube un archivo PDF');
      }
    }
  };

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file && file.type === 'application/pdf') {
      setFile(file);
      setError(null);
      setResultado(null);
    } else if (file) {
      setError('Por favor, sube un archivo PDF');
    }
  };

  const handleSubmit = async () => {
    if (!file) {
      setError('Selecciona un archivo PDF primero');
      return;
    }

    setLoading(true);
    setError(null);
    setResultado(null);

    const formData = new FormData();
    formData.append('pdf', file);

    try {
      const response = await axios.post(`${API_URL}/analizar/`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 120000
      });
      setResultado(response.data);
      cargarHistorial();
    } catch (err) {
      setError(err.response?.data?.error || 'Error al procesar el PDF');
    } finally {
      setLoading(false);
    }
  };

  const verDetalle = (reporte) => {
    setResultado({
      reporte: reporte,
      cache: true,
      mensaje: 'Viendo reporte histórico'
    });
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="app">
      <div className="header">
        <h1>
          📄 Detector de Páginas Duplicadas en PDF
        </h1>
        <p>Sube un PDF escaneado y detectaremos páginas repetidas automáticamente</p>
      </div>

      <div className="card">
        <div
          className={`upload-area ${dragActive ? 'dragging' : ''}`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          onClick={() => document.getElementById('file-input').click()}
        >
          <div className="upload-icon">📁</div>
          {file ? (
            <div className="file-info">
              <strong>📄 {file.name}</strong>
              <div style={{ marginTop: 5, fontSize: 12 }}>
                Tamaño: {formatFileSize(file.size)}
              </div>
              <div style={{ marginTop: 10, fontSize: 12, color: '#666' }}>
                Haz clic o arrastra para cambiar de archivo
              </div>
            </div>
          ) : (
            <div>
              <div>Arrastra un PDF aquí o haz clic para seleccionar</div>
              <div style={{ marginTop: 10, fontSize: 12, color: '#666' }}>
                Solo archivos PDF (máx. 100MB)
              </div>
            </div>
          )}
          <input
            id="file-input"
            type="file"
            accept=".pdf"
            onChange={handleFileChange}
            className="file-input"
          />
        </div>

        {file && (
          <div style={{ textAlign: 'center' }}>
            <button onClick={handleSubmit} disabled={loading}>
              {loading ? '🔍 Analizando...' : '🔍 Analizar PDF'}
            </button>
          </div>
        )}

        {loading && (
          <div className="loading">
            <div className="spinner"></div>
            <p>Analizando páginas... Esto puede tomar unos segundos</p>
            <p style={{ fontSize: 12, color: '#666', marginTop: 10 }}>
              Procesando PDF, convirtiendo páginas y comparando...
            </p>
          </div>
        )}

        {error && (
          <div className="resultado error">
            <strong>❌ Error:</strong> {error}
          </div>
        )}

        {resultado && (
          <div className={`resultado ${resultado.cache ? 'cache' : ''}`}>
            {resultado.cache && (
              <div style={{ marginBottom: 10, padding: 8, background: '#dbeafe', borderRadius: 5 }}>
                💾 <strong>{resultado.mensaje || 'Resultado desde caché'}</strong> (este PDF ya había sido analizado)
              </div>
            )}
            <pre>{resultado.reporte.resultado_texto}</pre>
            <div style={{ marginTop: 10, fontSize: 13, color: '#666', display: 'flex', gap: 15, flexWrap: 'wrap' }}>
              <span>📊 Total páginas: {resultado.reporte.total_paginas}</span>
              <span>⭐ Páginas únicas: {resultado.reporte.paginas_unicas}</span>
              <span>🔄 Páginas duplicadas: {resultado.reporte.paginas_duplicadas}</span>
              <span>📅 Analizado: {new Date(resultado.reporte.created_at).toLocaleString('es-CL')}</span>
            </div>
          </div>
        )}
      </div>

      {historial.length > 0 && (
        <div className="historial">
          <div className="card">
            <h3>📜 Historial de Análisis</h3>
            {historial.map((item) => (
              <div key={item.id} className="historial-item" onClick={() => verDetalle(item)}>
                <div className="historial-item-header">
                  <span className="historial-filename">📄 {item.nombre_archivo}</span>
                  <span className="historial-date">
                    📅 {new Date(item.created_at).toLocaleString('es-CL')}
                  </span>
                </div>
                <div className="historial-stats">
                  <span className="stat">📄 Total: {item.total_paginas}</span>
                  <span className="stat">⭐ Únicas: {item.paginas_unicas}</span>
                  <span className="stat">🔄 Duplicadas: {item.paginas_duplicadas}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {historial.length === 0 && !loading && (
        <div className="card">
          <div className="empty-state">
            📭 Aún no hay análisis realizados
            <div style={{ marginTop: 10, fontSize: 12 }}>
              Sube tu primer PDF para comenzar
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;