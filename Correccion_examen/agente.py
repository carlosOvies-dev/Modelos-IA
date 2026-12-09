import os
import operator
from typing import Annotated
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode, tools_condition

from herramientas import CATALOGO, HERRAMIENTAS

# Cargo las variables del archivo .env
load_dotenv()

clave_google = os.getenv("GOOGLE_API_KEY")
url_proxy = os.getenv("GOOGLE_GEMINI_BASE_URL")
modelo_ollama = os.getenv("MODELO_OLLAMA", "qwen2.5:7b-instruct")

# Si hay API Key de Google uso el proxy de clase; si no, tiro de Ollama en local
if clave_google:
    print("Usando Gemini (API de Google / Proxy)")
    modelo_llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=clave_google,
        base_url=url_proxy,
        temperature=0,
        max_output_tokens=1024,
    )
else:
    print(f"Sin API Key de Google. Usando Ollama local con: {modelo_ollama}")
    modelo_llm = ChatOllama(
        model=modelo_ollama,
        temperature=0,
    )

# Le enseño al modelo qué herramientas tiene disponibles
modelo_con_herramientas = modelo_llm.bind_tools(HERRAMIENTAS)


class EstadoAgente(MessagesState):
    skills_activas: Annotated[list[str], operator.add]


PROMPT_SISTEMA = f"""Eres un asistente para docentes de Formación Profesional. Responde siempre en español.

Tienes estas SKILLS disponibles (nombre: descripción):
{CATALOGO}

Cómo usar las skills:
- Si la petición encaja con la descripción de una skill, llama PRIMERO a cargar_skill con su nombre
  y sigue sus instrucciones al pie de la letra (incluido leer recursos si lo piden).
- No cargues skills que no necesites."""


def nodo_agente(estado: EstadoAgente):
    """Llama al LLM pasándole las instrucciones del sistema y el historial de mensajes."""
    respuesta = modelo_con_herramientas.invoke(
        [SystemMessage(PROMPT_SISTEMA)] + estado["messages"]
    )
    return {"messages": [respuesta]}


# Monto el grafo: START -> agente <-> herramientas -> END
constructor = StateGraph(EstadoAgente)
constructor.add_node("agente", nodo_agente)
constructor.add_node("herramientas", ToolNode(HERRAMIENTAS, handle_tool_errors=True))

constructor.add_edge(START, "agente")
constructor.add_conditional_edges(
    "agente", tools_condition, {"tools": "herramientas", END: END}
)
constructor.add_edge("herramientas", "agente")

agente_corrector = constructor.compile()


def sacar_texto(mensaje) -> str:
    """Extrae el texto limpio de la respuesta de Gemini."""
    if isinstance(mensaje.content, str):
        return mensaje.content
    return "".join(bloque.get("text", "") for bloque in mensaje.content if isinstance(bloque, dict))


def evaluar_una_respuesta(pregunta: str, respuesta_alumno: str) -> str:
    """Envía una sola pregunta y respuesta al agente y devuelve la corrección generada."""
    peticion = (
        f"Corrige y evalúa la siguiente respuesta de un alumno.\n"
        f"Pregunta: {pregunta}\n"
        f"Respuesta del alumno: {respuesta_alumno}"
    )
    
    estado_final = agente_corrector.invoke(
        {"messages": [HumanMessage(peticion)]},
        config={"recursion_limit": 15},
    )
    
    ultimo_mensaje = estado_final["messages"][-1]
    return sacar_texto(ultimo_mensaje)