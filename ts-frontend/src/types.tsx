// Define la estructura de cada registro que viene de la API
export interface TraceabilityRecord {
  // Campos del PDF
  num_factura: number | null;
  id: number | null;
  page: number | null;
  Date: string | null;
  Total_Albaran: string | null;
  Total_Base: string | null;
  Type: string | null;
  
  // Campos del Excel
  Pedido: string | null;
  Fecha: string | null;
  Hora: string | null;
  Actualizada: string | null;
  Proveedor: string | null;
  Condiciones: string | null;
  Vendedor: string | null;

  // Campo común y el más importante
  ID_Albaran: string;
  _merge: 'excel' | 'pdf' | 'both';
}