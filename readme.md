# Pharmacy Invoice Reconciliation API

A FastAPI service designed to automate the reconciliation of pharmacy invoices (from Alliance Healthcare) against stock delivery data (from Farmatic). This tool uses Google Cloud Document AI to extract data from PDFs and compares it against an Excel export.

## Project Overview

This API solves a specific business problem for pharmacies: manually verifying that every delivery note (albarán) for received stock, as listed in their Farmatic management software, is correctly included in the summary invoice provided by their supplier, Alliance Healthcare.

The process is:

- **An Excel file** is exported from Farmatic, listing all received delivery notes for a period.

- **PDF invoice** is received from Alliance Healthcare, which should itemize these same delivery notes.

- The API ingests both files.

- It uses a custom Google Cloud Document AI **Custom Extractor** to read the PDF invoice, which has been specifically trained on the Alliance Healthcare format.

- It compares the list of delivery notes (ID_Albaran) from the Excel against the list extracted from the PDF.

- It returns a JSON report highlighting any discrepancies, showing which notes are matched, which are missing from the invoice, and which are on the invoice but not in the Excel log.


## Visual Examples

### Example Farmatic Excel Input

![Screenshot from Excel](./aux/Screenshot_excel.png)

### Custom Extractor PDF Invoice

![Screenshot from PDF](./aux/Screenshot_pdf.png)

### Output Example JSON

```json
{
        "num_factura":39018396.0,
        "id":10.0,
        "page":1.0,
        "Date":"2025-06-21T00:00:00.000",
        "ID_Albaran":"39G64848",
        "Total_Albaran":"24,54",
        "Total_Base":"22,03\n03",
        "Type":"NETOS PLUS",
        "Pedido":"66.748",
        "Fecha":"23\/06\/25",
        "Hora":"09:10",
        "Actualizada":"Sí",
        "Proveedor":"2 - ALLIANCE HEALTHCARE",
        "Condiciones":"DIARIA",
        "Vendedor":"5 - ROSA",
        "_merge":"both"
    }
```

## Installation
1. Clone the repository:

```bash
git clone <your-repository-url>
cd <repository-name>
```

2. Create a virtual environment and install dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip fastapi uvicorn "google-cloud-documentai>=2.0.0" "google-cloud-storage" pandas openpyxl
```

3. Set Environment Variables: Set your GCP credentials path.

```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/your/gcp-service-account-key.json"
```

4. Run the aplication:

```bash
uvicorn main:app --reload
```
