---
name: rubrica-fp
description: Corrige y puntúa la respuesta de un alumno a una pregunta técnica usando la rúbrica del departamento. Úsala cuando pidan corregir, evaluar, puntuar o dar feedback a una respuesta.
---
# Corrección con rúbrica

1. Lee primero el fichero `rubrica.md` de esta skill (herramienta leer_recurso_skill). No inventes criterios.
2. Puntúa CADA criterio de la rúbrica y justifica la puntuación en una frase.
3. Suma la nota final sobre 10.
4. Termina con un feedback para el alumno: una cosa que ha hecho bien y una concreta que debe mejorar.

Formato de salida: una tabla Markdown (Criterio | Puntos | Justificación), la nota final en negrita y el feedback.
```[cite: 6]

Y ya que estás ahí, comprueba que `skills/rubrica-fp/rubrica.md` tampoco esté vacío; si lo está, pégale esto y guarda:

```markdown
# Rúbrica del departamento (preguntas de desarrollo corto)

| Criterio | Máx. | Qué se valora |
|---|---|---|
| Corrección técnica | 5 | La definición es correcta y no contiene errores conceptuales. |
| Precisión del vocabulario | 2 | Usa los términos técnicos adecuados (p. ej. entrenamiento, validación, generalización). |
| Ejemplo o aplicación | 2 | Incluye un ejemplo propio que demuestra comprensión. |
| Claridad | 1 | Se entiende a la primera, sin ambigüedades. |

Penalización: si la respuesta es una sola frase vaga, la corrección técnica no puede superar 2 puntos.
```[cite: 6]

**Dónde retomar la guía:** En cuanto guardes esos dos archivos, retoma en el **paso 3** ejecutando `python main.py`.