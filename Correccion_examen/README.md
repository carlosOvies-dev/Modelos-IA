# Corrector automático de exámenes con LangGraph y Skills

## Descripción de lo que hace el programa

Este programa evalúa exámenes en formato de texto plano (`.txt`) usando un agente construido con **LangGraph** y el sistema de *skills* (`rubrica-fp`).

El flujo que sigue es:
1. Lee el archivo de examen y separa cada pregunta numerada de su respuesta (detectando el renglón en blanco entre ambas).
2. Envía cada respuesta de una en una al agente para que cargue la skill `rubrica-fp`, consulte los criterios en `rubrica.md`, puntúe la respuesta sobre 10 y redacte feedback.
3. Guarda todas las correcciones en un archivo nuevo en la misma carpeta con el prefijo `CORR_` (por ejemplo, `CORR_examen_prueba.txt`).

Si configuras una clave de Google en el `.env`, usa **Gemini** (`gemini-3.5-flash-lite`, directo o con proxy). Si la dejas vacía, tira automáticamente de **Ollama en local** (`qwen2.5:7b-instruct`).

## Guía de instalación paso a paso

1. Clona el repositorio y entra en la carpeta del proyecto:

```bash
git clone [https://github.com/carlosOvies-dev/Modelos-IA.git](https://github.com/carlosOvies-dev/Modelos-IA.git)
cd Modelos-IA/Correccion_examen
```

2. Crea y activa un entorno virtual (recomendado Python 3.12):

```bash
# Con uv:
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt

# O con Python normal:
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Crea tu archivo `.env` a partir de la plantilla:

```bash
cp .env.example .env
```

- **Para usar Gemini:** rellena `GOOGLE_API_KEY` (y `GOOGLE_GEMINI_BASE_URL` si usas proxy).
- **Para usar Ollama en local:** deja `GOOGLE_API_KEY` vacía, asegúrate de tener Ollama abierto y el modelo descargado (`ollama pull qwen2.5:7b-instruct`).

4. Ejecuta el programa pasando tu archivo de examen (o sin argumentos para usar el de prueba):

```bash
python main.py examen_prueba.txt
```
