from docx import Document
from pypdf import PdfReader


# =========================================
# TXT
# =========================================

def leer_txt(ruta):

    with open(
        ruta,
        "r",
        encoding="utf-8"
    ) as archivo:

        return archivo.read()


# =========================================
# DOCX
# =========================================

def leer_docx(ruta):

    doc = Document(ruta)

    texto = "\n".join(
        p.text for p in doc.paragraphs
    )

    return texto


# =========================================
# PDF
# =========================================

def leer_pdf(ruta):

    reader = PdfReader(ruta)

    texto = ""

    for page in reader.pages:

        contenido = page.extract_text()

        if contenido:

            texto += contenido + "\n"

    return texto


# =========================================
# DETECTAR FORMATO
# =========================================

def obtener_texto(ruta):

    ruta_lower = ruta.lower()

    if ruta_lower.endswith(".txt"):

        return leer_txt(ruta)

    elif ruta_lower.endswith(".docx"):

        return leer_docx(ruta)

    elif ruta_lower.endswith(".pdf"):

        return leer_pdf(ruta)

    else:

        raise Exception(
            "Formato no soportado"
        )