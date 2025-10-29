import { useState } from 'react';
import { UploadForm } from './components/UploadForm';
import { ResultsReport } from './components/ResultReport';
import type { TraceabilityRecord } from './types';
import './App.css';

function App() {
  const [results, setResults] = useState<TraceabilityRecord[] | null>(null);
  const [error, setError] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(false);

  return (
    <div className="App">
      <header>
        <h1>TraceCheck</h1>
        <p>Sube tus archivos Excel y PDF para verificar los albaranes.</p>
      </header>
      <main>
        <UploadForm 
          onResults={setResults} 
          onError={setError}
          onLoading={setIsLoading}
        />
        
        {isLoading && <p className="loading">Cargando y procesando datos...</p>}
        {error && <p className="error">Error: {error}</p>}
        
        {results && <ResultsReport records={results} />}
      </main>
    </div>
  );
}

export default App;