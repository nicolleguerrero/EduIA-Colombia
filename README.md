# EduIA Colombia — Asistente educativo documental

Prototipo académico desarrollado con Streamlit para consultar documentos públicos sobre educación en Colombia. La aplicación recupera fragmentos relevantes mediante TF-IDF y similitud coseno, y muestra el nombre del documento, la página y el nivel de relevancia.

## Problema

Los estudiantes deben revisar documentos oficiales extensos para encontrar información sobre exámenes, competencias y créditos educativos. Esto dificulta la consulta rápida y la verificación de las fuentes.

## Objetivo

Facilitar la búsqueda de información educativa oficial mediante una interfaz sencilla que permita seleccionar documentos y consultar sus contenidos.

## Funcionalidades

- Carga de documentos PDF y TXT.
- Lectura automática de archivos ubicados en `data/`.
- División de documentos en fragmentos.
- Selección de un documento específico o consulta general.
- Recuperación mediante TF-IDF y similitud coseno.
- Identificación de páginas y fuentes recuperadas.
- Evaluación demostrativa del resultado.
- Advertencias sobre sesgos, privacidad y verificación.

## Funcionamiento

Pregunta del usuario → extracción de texto → fragmentación → TF-IDF → similitud coseno → fragmentos relevantes → fuente y página.

Esta versión es un sistema de recuperación documental. No genera respuestas nuevas mediante un modelo de lenguaje.

## Documentos utilizados

- Guía de orientación del Examen Saber 11.º 2025-2 — Icfes.
- Guía de orientación del Examen Saber TyT 2025-2 — Icfes.
- Documento metodológico de crédito educativo 2025-2 — ICETEX.
- Documento educativo público adicional.

Fuentes oficiales:

- https://www.icfes.gov.co/
- https://www.icetex.gov.co/
- https://www.mineducacion.gov.co/


## Ejecución local

```bash
pip install -r requirements.txt
python -m streamlit run app.py

## Datos y fuentes

Los documentos utilizados son públicos y están relacionados con educación en Colombia.
Se incluyen únicamente documentos destinados a fines académicos.

Antes de publicar los archivos completos, se revisaron sus condiciones de uso y
derechos de autor. Cuando no sea posible redistribuir un documento, se conserva
la referencia y el enlace hacia la fuente oficial.

No se incluyen datos personales, privados ni confidenciales.

## Pruebas realizadas

Se probaron consultas sobre los documentos de Saber 11.º, Saber TyT e ICETEX.

Ejemplos:

- ¿Qué pruebas componen el examen Saber 11.º?
- ¿Cuánto dura el cuadernillo estándar?
- ¿Qué es el subsidio de sostenimiento?

La aplicación muestra el documento, la página y el fragmento recuperado para
permitir la verificación manual de la información.

## Técnicas de inteligencia artificial

Esta versión implementa recuperación documental mediante TF-IDF y similitud coseno.

- TF-IDF representa los textos según la importancia de sus palabras.
- La similitud coseno compara la pregunta con los fragmentos disponibles.
- Los fragmentos con mayor similitud se muestran como fuentes recuperadas.

No se implementó aprendizaje supervisado ni agrupamiento no supervisado en esta
versión. Tampoco se utiliza un modelo generativo. Estas funcionalidades quedan
como trabajo futuro.

## Limitaciones

El sistema depende de coincidencias de palabras y puede no reconocer sinónimos,
preguntas ambiguas o relaciones complejas entre conceptos. Por esta razón,
el usuario debe revisar siempre el fragmento original y la fuente oficial.

## Autoría

Proyecto Integrador de Aula — Inteligencia Artificial 1.

Autor: NDJG
Institución: UNIVERSITARIA DE COLOMBIA 
Año: 2026
