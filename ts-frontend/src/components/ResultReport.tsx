import React from 'react';
import type { TraceabilityRecord } from '../types';
import './ResultReports.css'; // Agregaremos estilos en este archivo

interface ResultsReportProps {
  records: TraceabilityRecord[];
}

const RecordCard: React.FC<{ record: TraceabilityRecord }> = ({ record }) => {
  const validEntries = Object.entries(record).filter(([_key, value]) => value !== null);
  
  return (
    <div className={`card ${record._merge}`}>
      <h4>Albarán: {record.ID_Albaran}</h4>
      <ul>
        {validEntries.map(([key, value]) => (
          key !== 'ID_Albaran' && (
            <li key={key}>
              <strong>{key}:</strong> {String(value)}
            </li>
          )
        ))}
      </ul>
    </div>
  );
};

export const ResultsReport: React.FC<ResultsReportProps> = ({ records }) => {
  const both = records.filter(r => r._merge === 'both');
  const excelOnly = records.filter(r => r._merge === 'excel');
  const pdfOnly = records.filter(r => r._merge === 'pdf');

  return (
    <div className="report-container">
      <h2>Resumen del Informe</h2>
      
      <section>
        <h3>✅ Coincidencias ({both.length})</h3>
        <div className="card-grid">
          {both.length > 0 ? both.map((rec, i) => <RecordCard key={i} record={rec} />) : <p>No se encontraron coincidencias.</p>}
        </div>
      </section>

      <section>
        <h3>📄 Solo en PDF ({pdfOnly.length})</h3>
        <div className="card-grid">
          {pdfOnly.length > 0 ? pdfOnly.map((rec, i) => <RecordCard key={i} record={rec} />) : <p>No hay registros únicos en el PDF.</p>}
        </div>
      </section>

      <section>
        <h3>📊 Solo en Excel ({excelOnly.length})</h3>
        <div className="card-grid">
          {excelOnly.length > 0 ? excelOnly.map((rec, i) => <RecordCard key={i} record={rec} />) : <p>No hay registros únicos en el Excel.</p>}
        </div>
      </section>
    </div>
  );
};