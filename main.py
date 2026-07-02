from fastapi import FastAPI, HTTPException, Path, UploadFile, File, Form
from google.cloud import storage
import os
import uvicorn

from google.cloud import documentai
from google.api_core.client_options import ClientOptions
import io

import pandas as pd
from fastapi.staticfiles import StaticFiles

from typing import List, Any

import openpyxl

import json

app = FastAPI()

#OUTPUT_DIR = "output_data"
#os.makedirs(OUTPUT_DIR, exist_ok=True)


@app.post("/upload/")
async def upload(
    excel: UploadFile = File(...),
    pdf: UploadFile = File(...),
    id: str = Form(...)
):
    excel_bytes = await excel.read()
    excel_content = excel_to_df(excel_bytes)
    pdf_content = await pdf.read()
    print("ha entrado")

    """
    BUCKET_NAME = os.getenv('GCS_BUCKET_NAME', 'bucket_pdf_excel')
    storage_client = storage.Client()
    bucket = storage_client.bucket(BUCKET_NAME)

    # Subir Excel
    excel.file.seek(0)
    excel_blob = bucket.blob(f"{id}_excel.xlsx")
    excel_blob.upload_from_file(excel.file, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

    # Subir PDF
    pdf.file.seek(0)
    pdf_blob = bucket.blob(f"{id}_pdf.pdf")
    pdf_blob.upload_from_file(pdf.file, content_type='application/pdf')
    """ 

    try:

        Dict_pdf = pdf_dcoument_ia(pdf_content)
        
        rename_dict = {col: 'ID_Albaran' for col in excel_content.columns if 'albar' in str(col).lower()}
        excel_content = excel_content.rename(columns=rename_dict)



        df_resultado = pd.merge(
            Dict_pdf, 
            excel_content, 
            how='outer', 
            on='ID_Albaran', 
            suffixes=('_pdf', '_excel'), 
            indicator=True
        )

        df_resultado['_merge'] = df_resultado['_merge'].map({
            'both': 'both',
            'left_only': 'pdf',
            'right_only': 'excel'
        }).rename("FlagJoin")

        resultado_json_str = df_resultado.to_json(orient='records', date_format='iso')
        
        return json.loads(resultado_json_str)

    except Exception as e:
        raise e
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al procesar los archivos: {str(e)}")

# DEPACRATED FUNCTIONALITY
@app.post("/ocr-document-ai/")
async def ocr_document_ai_from_pdf(
    pdf: UploadFile = File(...),
    id: str = Form(...)
):
    """
    Extrae texto de un PDF usando Google Cloud Document AI
    """
    try:
        pdf_content = await pdf.read()

        location = "eu"
        
        api_endpoint = f"{location}-documentai.googleapis.com"

        client_options = ClientOptions(api_endpoint=api_endpoint)

        client = documentai.DocumentProcessorServiceClient(client_options=client_options)

        #client = documentai.DocumentProcessorServiceClient()
        
        #processor_name = os.getenv('DOCUMENT_AI_PROCESSOR_NAME', 'projects/rare-mechanic-465220-b3/locations/eu/processors/94f40337747d356d')
        processor_name = "projects/rare-mechanic-465220-b3/locations/eu/processors/9e9f4aa088e45c34"

        document = documentai.Document(
            content=pdf_content,
            mime_type='application/pdf'
        )
        
        request = documentai.ProcessRequest(
            name=processor_name,
            inline_document=document
        )
        
        result = client.process_document(request=request)
        output_request = result.document

        entities = entities_to_df(output_request)

        
        return 0
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error procesando con Document AI: {str(e)}")


def excel_to_df(excel):
    try:
        input_excel = pd.read_excel(
            io.BytesIO(excel), 
            engine="openpyxl", 
            header=0
        )
        
        return input_excel
    
    except Exception as e:
        print(f"Error al leer el archivo Excel: {e}")
        return None




def entities_to_df(entities: List[Any]) -> pd.DataFrame:
    data_for_df = []
    num_factura_info = {}
    TARGET_ATTRIBUTES = {"page", "Date", "ID_Albaran", "Total_Albaran", "Total_Base", "Type"}

    for entity in entities.entities:
        if entity.type_ == "num_factura":
            num_factura_info = {
                "num_factura": entity.mention_text,
            }
            break

    for i, entity in enumerate(entities.entities):
        if not hasattr(entity, 'properties') and entity.properties:
            continue

        record = {
            "num_factura": num_factura_info.get("num_factura"),
            "id": i,
            "page": None,
            "Date": None,
            "ID_Albaran": None,
            "Total_Albaran": None,
            "Total_Base": None,
            "Type": None,
        }
        for attribute in entity.properties:
            if attribute.type_ in TARGET_ATTRIBUTES:
                record[attribute.type_] = attribute.mention_text
                if record["page"] is None: 
                    record["page"] = attribute.page_anchor.page_refs[0].page

        data_for_df.append(record)

    df = pd.DataFrame(data_for_df)
    return df


def pdf_dcoument_ia(pdf_content: bytes):
    """
    Función individual que extrae texto de un PDF usando Google Cloud Document AI.
    Recibe el contenido del PDF en bytes.
    """
    try:
        location = "eu"
        api_endpoint = f"{location}-documentai.googleapis.com"
        print(api_endpoint)
        client_options = ClientOptions(api_endpoint=api_endpoint)
        client = documentai.DocumentProcessorServiceClient(client_options=client_options)

        print(client)

        # Reemplaza con tu processor_name
        processor_name = "...."

        document = documentai.Document(
            content=pdf_content,
            mime_type='application/pdf'
        )
        
        
        request = documentai.ProcessRequest(
            name=processor_name,
            inline_document=document
        )
        print(request)
        result = client.process_document(request=request)
        document_output = result.document


        entities_df = entities_to_df(document_output)

        # Convierte el DataFrame a un formato compatible con JSON (lista de diccionarios)
        #.to_dict(orient='records')
        return entities_df
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error procesando con Document AI: {str(e)}")
    

@app.get("/relacionar/{id}")
def relacionar_desde_archivos(id: str = Path(..., description="El ID único usado al subir los archivos")):
    """
    Lee los archivos JSON procesados (del PDF y Excel) para un ID específico
    y devuelve el resultado de la unión (full outer join).
    """
    OUTPUT_DIR = 0
    ruta_excel_json = os.path.join(OUTPUT_DIR, f"{id}_excel.json")
    ruta_pdf_json = os.path.join(OUTPUT_DIR, f"{id}_pdf.json")

    if not os.path.exists(ruta_excel_json) or not os.path.exists(ruta_pdf_json):
        raise HTTPException(status_code=404, detail=f"No se encontraron los archivos procesados para el ID: {id}")

    try:
        df_pdf = pd.read_json(ruta_pdf_json)
        df_excel = pd.read_json(ruta_excel_json)
        
        rename_dict = {col: 'ID_Albaran' for col in df_excel.columns if 'albar' in str(col).lower()}
        df_excel = df_excel.rename(columns=rename_dict)

        df_resultado = pd.merge(
            df_pdf, 
            df_excel, 
            how='outer', 
            on='ID_Albaran', 
            suffixes=('_pdf', '_excel'), 
            indicator=True
        )

        df_resultado['_merge'] = df_resultado['_merge'].map({
            'both': 'both',
            'left_only': 'pdf',
            'right_only': 'excel'
        }).rename("FlagJoin")


        resultado_json = df_resultado.to_dict(orient='records')

        ruta_resultado_json = os.path.join(OUTPUT_DIR, f"resultado.json")

        df_resultado.to_json(
            ruta_resultado_json,
            orient='records',
            indent=4,
            force_ascii=False,
            date_format='iso'  # Formato estándar para fechas
        )

        resultado_json_str = df_resultado.to_json(orient='records', date_format='iso')
        
        return json.loads(resultado_json_str)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al relacionar los archivos: {str(e)}")

# TENIR CUIDADO del tema de directori DEPEN SI DEBUG o RUN,
app.mount("/", StaticFiles(directory="PDF_microservice/ts-frontend/dist", html=True), name="static")