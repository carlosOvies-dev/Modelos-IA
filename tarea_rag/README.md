# Sistema RAG sobre Animales Marinos

Proyecto de Recuperación Aumentada por Generación (RAG) en Python usando ChromaDB, `BAAI/bge-m3` para embeddings, LangGraph para el flujo de consulta y Ollama (en local) o Gemini (en la nube) como modelo de chat.

## Estructura del proyecto

- `docs/`: documentos de prueba en distintos formatos (`.txt`, `.md`, `.docx`, `.pdf`).
- `chunking.py`: lee los documentos y los divide en trozos (chunks) conservando sus metadatos.
- `indexar.py`: convierte los chunks en vectores y los guarda en la base de datos local `chroma_rag/`.
- `chat_rag.py`: chat en terminal con grafo sencillo de LangGraph (`recuperar` -> `generar`) y umbral de similitud `0.40`.
- `.env.example`: plantilla con las variables de entorno necesarias.

## Requisitos previos

1. Crear y activar un entorno virtual e instalar dependencias:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r tarea_rag/requirements.txt
   ```

2. Si se va a usar en local con **Ollama**, descargar el modelo configurado:
   ```bash
   ollama pull qwen2.5:7b-instruct
   ```

3. Copiar `.env.example` a `.env` dentro de `tarea_rag/` y revisar las variables:
   ```bash
   cp tarea_rag/.env.example tarea_rag/.env
   ```
   - Si `API_KEY_IA` se deja vacía, el chat usará **Ollama** en local.
   - Si se añade una clave en `API_KEY_IA`, el chat usará **Gemini**.
   - `TAMANO_CHUNK` y `SOLAPAMIENTO` controlan cómo se cortan los textos al indexar (valores recomendados tras las pruebas: `600` y `100`).

## Uso

1. Indexar los documentos en ChromaDB (hay que ejecutarlo cada vez que se cambien los archivos de `docs/` o el tamaño de chunk en `.env`):
   ```bash
   python tarea_rag/indexar.py
   ```

2. Iniciar el chat RAG:
   ```bash
   python tarea_rag/chat_rag.py
   ```
