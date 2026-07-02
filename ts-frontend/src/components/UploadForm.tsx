import React, { useState } from 'react';
import type { TraceabilityRecord } from '../types';

interface UploadFormProps {
  onResults: (data: TraceabilityRecord[]) => void;
  onError: (message: string) => void;
  onLoading: (isLoading: boolean) => void;
}

export const UploadForm: React.FC<UploadFormProps> = ({ onResults, onError, onLoading }) => {
  const [id, setId] = useState('informe-1'); // Un ID de ejemplo
  const [excelFile, setExcelFile] = useState<File | null>(null);
  const [pdfFile, setPdfFile] = useState<File | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!excelFile || !pdfFile) {
      onError('Por favor, selecciona ambos archivos.');
      return;
    }

    onLoading(true);
    onError(''); // Limpiar errores previos

    const formData = new FormData();
    formData.append('id', id);
    formData.append('excel', excelFile);
    formData.append('pdf', pdfFile);

    try {
      const resultsResponse = await fetch(`https://tracecheck-1097726580825.europe-southwest1.run.app/upload/`, {
        method: 'POST',
        body: formData,
      });
      if(!resultsResponse.ok) {
        throw new Error(`Error al obtener los datos relacionados: ${resultsResponse.statusText}`);
      }
      
      if(!resultsResponse.ok) {
        throw new Error(`Error al obtener los datos relacionados: ${resultsResponse.statusText}`);
      }
        
      
      const finalData = await resultsResponse.json();
      onResults(finalData);

    } catch (err: any) {
      onError(err.message);
    } finally {
      onLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="upload-form">
      <div>
        <label htmlFor="id">ID del Informe:</label>
        <input type="text" id="id" value={id} onChange={(e) => setId(e.target.value)} required />
      </div>
      <div>
        <label htmlFor="excel">Archivo Excel:</label>
        <input type="file" id="excel" accept=".xlsx,.xls" onChange={(e) => setExcelFile(e.target.files ? e.target.files[0] : null)} required />
      </div>
      <div>
        <label htmlFor="pdf">Archivo PDF:</label>
        <input type="file" id="pdf" accept=".pdf" onChange={(e) => setPdfFile(e.target.files ? e.target.files[0] : null)} required />
      </div>
      <button type="submit">Generar Informe</button>
    </form>
  );
};