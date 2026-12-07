from pathlib import Path
from typing import Annotated
from langchain_core.messages import ToolMessage
from langchain_core.tools import tool, InjectedToolCallId
from langgraph.types import Command

# Apunto a la carpeta 'skills' que está al lado de este archivo .py
CARPETA_SKILLS = Path(__file__).parent / "skills"


def leer_skill_md(ruta: Path) -> tuple[dict, str]:
    """Separa un SKILL.md en su cabecera (diccionario) y sus instrucciones (texto)."""
    texto = ruta.read_text(encoding="utf-8")
    _, cabecera, cuerpo = texto.split("---", 2)
    metadatos = {}
    for linea in cabecera.strip().splitlines():
        clave, valor = linea.split(":", 1)
        metadatos[clave.strip()] = valor.strip()
    return metadatos, cuerpo.strip()


def descubrir_skills(carpeta: Path) -> dict:
    """Busca todas las skills dentro de la carpeta y guarda su descripción y ruta."""
    skills_encontradas = {}
    for archivo_skill in sorted(carpeta.glob("*/SKILL.md")):
        metadatos, _ = leer_skill_md(archivo_skill)
        skills_encontradas[metadatos["name"]] = {
            "descripcion": metadatos["description"],
            "carpeta": archivo_skill.parent,
        }
    return skills_encontradas


def ruta_dentro_de_skill(nombre_skill: str, ruta_relativa: str) -> Path:
    """Comprueba que el archivo pedido está dentro de la carpeta de la skill (seguridad)."""
    if nombre_skill not in SKILLS:
        raise ValueError(f"No existe la skill '{nombre_skill}'. Disponibles: {list(SKILLS)}")
    
    carpeta_base = SKILLS[nombre_skill]["carpeta"].resolve()
    ruta_final = (carpeta_base / ruta_relativa).resolve()
    
    if not ruta_final.is_relative_to(carpeta_base):
        raise ValueError("Acceso denegado: el archivo está fuera de la carpeta de la skill.")
    if not ruta_final.is_file():
        raise ValueError(f"La skill '{nombre_skill}' no tiene el archivo '{ruta_relativa}'.")
    return ruta_final


# Cargo el catálogo de skills nada más importar este archivo
SKILLS = descubrir_skills(CARPETA_SKILLS)
CATALOGO = "\n".join(
    f"- {nombre}: {info['descripcion']}" for nombre, info in SKILLS.items()
)


@tool
def cargar_skill(nombre: str, tool_call_id: Annotated[str, InjectedToolCallId]) -> Command:
    """Carga las instrucciones completas de una skill del catálogo.
    Llámala ANTES de hacer una tarea que encaje con la descripción de una skill."""
    try:
        _, instrucciones = leer_skill_md(ruta_dentro_de_skill(nombre, "SKILL.md"))
    except ValueError as error:
        return Command(update={"messages": [ToolMessage(f"ERROR: {error}", tool_call_id=tool_call_id)]})
    
    carpeta = SKILLS[nombre]["carpeta"]
    archivos_extra = [
        str(f.relative_to(carpeta))
        for f in sorted(carpeta.rglob("*"))
        if f.is_file() and f.name != "SKILL.md" and "__pycache__" not in f.parts
    ]
    
    texto = f"# Skill '{nombre}' cargada\n\n{instrucciones}\n\nFicheros de la skill: {archivos_extra or 'ninguno'}"
    return Command(
        update={
            "messages": [ToolMessage(texto, tool_call_id=tool_call_id)],
            "skills_activas": [nombre],
        }
    )


@tool
def leer_recurso_skill(nombre: str, fichero: str) -> str:
    """Lee un fichero de referencia de una skill ya cargada (por ejemplo 'rubrica.md')."""
    try:
        return ruta_dentro_de_skill(nombre, fichero).read_text(encoding="utf-8")
    except ValueError as error:
        return f"ERROR: {error}"


# Lista de herramientas que le vamos a dar al agente
HERRAMIENTAS = [cargar_skill, leer_recurso_skill]