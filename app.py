import streamlit as st
import re
from pathlib import Path
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA_DIR = Path(__file__).parent / "data"
st.set_page_config(page_title="EduIA Colombia", page_icon="🎓", layout="wide")
st.title("🎓 EduIA Colombia")
st.caption("Asistente educativo basado en documentos · Prototipo académico")
st.info("Carga documentos públicos sobre educación en Colombia, haz preguntas y consulta las fuentes recuperadas. Verifica siempre la información con las entidades oficiales.")

def records_from_pdf(file_obj, name):
    reader = PdfReader(file_obj)
    return [{"source": name, "page": i + 1, "text": p.extract_text() or ""}
            for i, p in enumerate(reader.pages) if (p.extract_text() or "").strip()]

def records_from_txt(file_obj, name):
    text = file_obj.getvalue().decode("utf-8", errors="ignore")
    return [{"source": name, "page": None, "text": text}] if text.strip() else []

def chunk_records(records, size=1000, overlap=150):
    chunks = []
    for rec in records:
        text = " ".join(rec["text"].split())
        start = 0
        while start < len(text):
            part = text[start:start + size]
            if part.strip():
                chunks.append({**rec, "text": part})
            start += size - overlap
    return chunks

def repo_records():
    found = []
    DATA_DIR.mkdir(exist_ok=True)

    for path in DATA_DIR.iterdir():
        if path.name.lower() == "leeme.txt":
            continue

        try:
            if path.suffix.lower() == ".pdf":
                with path.open("rb") as f:
                    found.extend(records_from_pdf(f, path.name))

            elif path.suffix.lower() in {".txt", ".md"}:
                text = path.read_text(
                    encoding="utf-8",
                    errors="ignore"
                )

                if text.strip():
                    found.append({
                        "source": path.name,
                        "page": None,
                        "text": text
                    })

        except Exception as e:
            st.warning(f"No se pudo leer {path.name}: {e}")

    return found


def retrieve(question, chunks, vectorizer, matrix, k):
    qv = vectorizer.transform([question])
    scores = cosine_similarity(qv, matrix).ravel()

    paginas = re.findall(r"(?:página|pagina)\s+(\d+)", question.lower())

    if paginas:
        pagina_buscada = int(paginas[0])

        resultados_pagina = [
            (chunks[i], float(scores[i]))
            for i in range(len(chunks))
            if chunks[i]["page"] == pagina_buscada
            and scores[i] >= 0.01
        ]

        if resultados_pagina:
            resultados_pagina.sort(key=lambda x: x[1], reverse=True)
            return resultados_pagina[:k]

    indices = scores.argsort()[::-1][:k]

    return [
        (chunks[i], float(scores[i]))
        for i in indices
        if scores[i] >= 0.10
    ]

with st.sidebar:
    st.header("Configuración")

    k = st.slider(
        "Fragmentos a recuperar",
        min_value=1,
        max_value=4,
        value=2
    )

    st.caption(
        "La aplicación recupera fragmentos relevantes y muestra "
        "sus fuentes para verificación."
    )


st.subheader("1. Base de conocimiento")
uploads = st.file_uploader("Carga documentos PDF o TXT", type=["pdf", "txt"], accept_multiple_files=True)
records = repo_records()
for f in uploads or []:
    try:
        if f.name.lower().endswith(".pdf"):
            records.extend(records_from_pdf(f, f.name))
        else:
            records.extend(records_from_txt(f, f.name))
    except Exception as e:
        st.error(f"Error al leer {f.name}: {e}")
documentos_disponibles = sorted({
    r["source"] for r in records
})

documento_seleccionado = st.sidebar.selectbox(
    "Documento a consultar",
    ["Todos los documentos"] + documentos_disponibles
)

chunks = chunk_records(records)

if documento_seleccionado != "Todos los documentos":
    chunks = [
        chunk for chunk in chunks
        if chunk["source"] == documento_seleccionado
    ]

if chunks:
    vectorizer = TfidfVectorizer(
        lowercase=True,
        strip_accents="unicode",
        ngram_range=(1, 2)
    )

    matrix = vectorizer.fit_transform(
        [x["text"] for x in chunks]
    )

    st.success(
        f"Base preparada: {len(records)} páginas/archivos "
        f"y {len(chunks)} fragmentos."
    )
else:
    vectorizer, matrix = None, None

    st.warning(
        "Aún no hay documentos. Carga un PDF/TXT o coloca archivos "
        "dentro de la carpeta data del proyecto."
    )


st.subheader("2. Consulta")
question = st.text_area("Escribe tu pregunta", placeholder="Ejemplo: ¿Qué requisitos menciona el documento para solicitar una beca?")
if st.button("Consultar", type="primary", disabled=not (chunks and question.strip())):
    hits = retrieve(question, chunks, vectorizer, matrix, k)
    if not hits:
        st.warning("No encontré coincidencias. Prueba otra pregunta o agrega documentos pertinentes.")
    else:
        st.markdown("### Respuesta basada en las fuentes")

        mejor_fragmento = hits[0][0]

        texto_respuesta = (
            f"Encontré información relacionada en "
            f"**{mejor_fragmento['source']}**"
        )

        if mejor_fragmento["page"]:
            texto_respuesta += (
                f", página **{mejor_fragmento['page']}**."
            )
        else:
            texto_respuesta += "."

        st.write(texto_respuesta)

        st.info(
            "Esta respuesta muestra el fragmento más relevante. "
            "Verifica siempre la información en la fuente oficial."
        )

        st.write(mejor_fragmento["text"])

        st.markdown("### Fuentes recuperadas")
        for i, (item, score) in enumerate(hits, 1):
            label = f"[Fuente {i}] {item['source']}"
            if item["page"]:
                label += f" · página {item['page']}"
            with st.expander(f"{label} · relevancia {score:.2f}"):
                st.write(item["text"])

st.divider()
st.subheader("3. Evaluación del prototipo")
st.radio("¿Fue útil el resultado?", ["Sí", "Parcialmente", "No"], horizontal=True, key="feedback")
st.text_input("Comentario opcional")
if st.button("Registrar evaluación"):
    st.success("Gracias. En esta versión la evaluación es demostrativa y no se almacena.")

with st.expander("Sesgo, límites y uso responsable"):
    st.write(
        "- TF-IDF prioriza coincidencias de palabras y puede no reconocer todos los sinónimos.\n"
        "- La calidad depende de que los documentos estén actualizados y sean confiables.\n"
        "- El sistema muestra fragmentos recuperados, no sustituye la respuesta de una entidad oficial.\n"
        "- Verifica siempre la información en el documento original.\n"
        "- No cargues datos personales, confidenciales o sensibles.\n"
        "- Este prototipo no toma decisiones sobre admisiones, becas ni derechos de personas."
    )
