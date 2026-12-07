import re
import sys
from pathlib import Path
from agente import evaluar_una_respuesta


def separar_preguntas_examen(texto_examen: str) -> list[tuple[str, str]]:
    """Separa el texto del examen en una lista de parejas (pregunta, respuesta)."""
    # Corto el texto justo antes de cada línea que empiece por un número y ".-", "." o ")"
    bloques = re.split(r"(?m)^(?=\d+\s*(?:\.-|[.)])\s+)", texto_examen.strip())
    
    preguntas_y_respuestas = []
    for bloque in bloques:
        bloque_limpio = bloque.strip()
        if not bloque_limpio:
            continue
        
        # Divido en el primer renglón en blanco: arriba queda la pregunta, abajo la respuesta
        partes = re.split(r"\n\s*\n", bloque_limpio, maxsplit=1)
        pregunta = partes[0].strip()
        respuesta = partes[1].strip() if len(partes) > 1 else "(Sin respuesta)"
        
        preguntas_y_respuestas.append((pregunta, respuesta))
        
    return preguntas_y_respuestas


def corregir_examen(ruta_examen: str) -> Path:
    """Lee el archivo de examen, corrige cada respuesta una a una y guarda CORR_<nombre>."""
    archivo_original = Path(ruta_examen)
    if not archivo_original.is_file():
        raise FileNotFoundError(f"No se encuentra el archivo: {archivo_original}")

    texto_completo = archivo_original.read_text(encoding="utf-8")
    lista_preguntas = separar_preguntas_examen(texto_completo)
    
    print(f"Archivo leído: {archivo_original.name}")
    print(f"Preguntas encontradas: {len(lista_preguntas)}\n")
    
    resultados = [f"# Corrección del examen: {archivo_original.name}\n"]
    
    for numero, (pregunta, respuesta_alumno) in enumerate(lista_preguntas, start=1):
        print(f"Evaluando pregunta {numero}/{len(lista_preguntas)}...")
        correccion = evaluar_una_respuesta(pregunta, respuesta_alumno)
        
        bloque_corregido = (
            f"============================================================\n"
            f"PREGUNTA: {pregunta}\n\n"
            f"RESPUESTA DEL ALUMNO:\n{respuesta_alumno}\n\n"
            f"CORRECCIÓN:\n{correccion}\n"
        )
        resultados.append(bloque_corregido)
        
    # Guardo el resultado en la misma carpeta con el prefijo CORR_
    archivo_salida = archivo_original.with_name(f"CORR_{archivo_original.name}")
    archivo_salida.write_text("\n".join(resultados), encoding="utf-8")
    
    print(f"\n¡Listo! Corrección guardada en: {archivo_salida}")
    return archivo_salida


if __name__ == "__main__":
    # Si pasas el archivo por consola lo usa; si no, usa 'examen_prueba.txt' por defecto
    ruta = sys.argv[1] if len(sys.argv) > 1 else "examen_prueba.txt"
    corregir_examen(ruta)