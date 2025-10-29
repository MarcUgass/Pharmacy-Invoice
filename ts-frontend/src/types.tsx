export interface TraceabilityRecord {
  num_factura: number | null;
  id: number | null;
  
  page: number | null;
  Date: string | null;
  Total_Albaran: string | null;
  Total_Base: string | null;
  Type: string | null;
  
  Pedido: string | null;
  Fecha: string | null;
  Hora: string | null;
  Actualizada: string | null;
  Proveedor: string | null;
  Condiciones: string | null;
  Vendedor: string | null;

  ID_Albaran: string;
  _merge: 'excel' | 'pdf' | 'both';
}