# Pre-entrega 6 — Orquestador multi-agente

Proyecto educativo **básico** con LangGraph. El supervisor (OpenAI) decide cuándo pedir precios al **Investigador**, cuándo pedir un cálculo al **Analista** y cuándo terminar con una respuesta.

Usa datos **ficticios** del servicio NubeDemo; no requiere Pinecone, Tavily ni una base de datos real.

## Archivos

- `state.py`: estado compartido (`MessagesState` + campos extra).
- `agents/research_agent.py`: agente investigador y herramienta `buscar_precios`.
- `agents/analyst_agent.py`: agente analista y herramienta `calcular_ahorro`.
- `main.py`: supervisor, aristas condicionales y ejecución asíncrona.
- `demo.ipynb`: notebook para demostrar la delegación.
- `traza.json`: se genera **al ejecutar** `main.py`; contiene el flujo realmente obtenido, no un ejemplo inventado.

## Cómo ejecutarlo (Windows, Git Bash)

Se recomienda Python **3.12+**.

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
```

Copiar `.env.example` a `.env` y completar la clave de OpenAI:

```dotenv
OPENAI_API_KEY=tu_clave_real
OPENAI_MODEL=gpt-4o-mini
```

**No publicar `.env` ni API keys.** La API de OpenAI requiere créditos disponibles.

Ejecutar:

```bash
python main.py
```

O una pregunta explícita:

```bash
python main.py "¿Cuánto cuestan los planes de NubeDemo y cuál es el ahorro anual del Básico frente al Pro?"
```

El resultado muestra el orden real de delegación y crea `traza.json`. Para reproducir la demostración en el notebook, abrir `demo.ipynb` en VS Code y ejecutar sus celdas con el entorno `.venv` seleccionado.

## Datos ficticios

- **NubeDemo Básico**: $10.000 por mes.
- **NubeDemo Pro**: $16.000 por mes.
- Diferencia mensual esperada: $6.000.
- Ahorro anual esperado: $72.000.

Estos números son valores **de prueba**, no precios reales.

## Diagrama del grafo

```mermaid
flowchart TD
    INICIO([Inicio]) --> SUP[Supervisor - LLM]
    SUP -->|Investigar| INV[Agente Investigador]
    SUP -->|Calcular| ANA[Agente Analista]
    INV --> SUP
    ANA --> SUP
    SUP -->|Finalizar| FIN([END])
```

## Topología y validación

Se eligió un grafo **jerárquico** porque el supervisor concentra las decisiones de delegación. Cada especialista tiene una responsabilidad distinta: uno consulta datos y otro los procesa. Los resultados se guardan en campos separados (`datos` y `analisis`) para evitar perder información.

El supervisor utiliza una salida estructurada con `Literal["investigador", "analista", "FINISH"]` y decide la siguiente ruta. Antes del cierre se verifica que existan ambos resultados y que el ahorro anual coincida con la diferencia mensual multiplicada por doce. Si hay un conflicto, se vuelve a solicitar el análisis. `recursion_limit=10` limita los ciclos.

Para mantenerlo simple, el investigador siempre consulta el servicio ficticio **NubeDemo**. No es un buscador general. Los especialistas se implementan como nodos con herramientas `@tool`, no como agentes ReAct independientes; la decisión dinámica está en el supervisor.

## Qué demostrar antes de entregar

1. Ejecutar `python main.py` con una API key válida.
2. Verificar en consola que intervienen el Investigador y el Analista.
3. Abrir el `traza.json` generado para confirmar las decisiones del Supervisor.
4. Ejecutar `demo.ipynb` y guardar la salida de sus celdas si se entrega como demostración.
5. Subir el código, el notebook y el README a GitHub sin incluir `.env`.

**Prueba realizada:** Se ejecutó `python main.py` correctamente utilizando OpenAI. El supervisor delegó la búsqueda de precios al Investigador, luego el cálculo del ahorro al Analista y finalmente cerró el flujo con `FINISH`. Se generó el archivo `traza.json` con el registro de ejecución.   
