"""Pre-entrega 6: supervisor + investigador + analista, con LangGraph."""
import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

from agents.analyst_agent import analista
from agents.research_agent import investigador
from state import Estado

load_dotenv(override=True)


class Decision(BaseModel):
    """Decisión del supervisor: a quién delegar o cuándo terminar."""
    siguiente: Literal["investigador", "analista", "FINISH"] = Field(
        description="Próximo nodo, elegido según la información disponible"
    )
    respuesta: str = Field(
        default="", description="Respuesta final breve, solo cuando siguiente sea FINISH"
    )


MODELO = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


async def supervisor(state: Estado) -> dict:
    """Un LLM decide a qué especialista delegar y valida antes de terminar."""
    llm = ChatOpenAI(model=MODELO, temperature=0)
    pregunta = next(
        (str(m.content) for m in state["messages"] if isinstance(m, HumanMessage)),
        "",
    )
    contexto = {
        "pregunta": pregunta,
        "investigacion": state.get("datos"),
        "analisis": state.get("analisis"),
        "pasos": state.get("pasos", 0),
    }
    instrucciones = (
        "Sos el supervisor de dos especialistas: investigador y analista. "
        "Debés contestar la pregunta del usuario sobre los precios de NubeDemo y "
        "el ahorro anual entre sus planes. Primero necesitás datos del investigador; "
        "después, cálculos del analista. Elegí el siguiente agente de acuerdo "
        "con el estado. Cuando ambos hayan terminado, validá que la diferencia "
        "mensual multiplicada por 12 coincida con el ahorro anual, y recién "
        "entonces elegí FINISH con una respuesta corta en español. "
        "No inventes precios ni cálculos. Si faltan datos, no finalices. "
        "Si algo es inconsistente, pedí rehacer el análisis."
    )
    decision = await llm.with_structured_output(Decision).ainvoke([
        SystemMessage(content=instrucciones),
        HumanMessage(content=json.dumps(contexto, ensure_ascii=False)),
    ])
    siguiente = decision.siguiente
    datos = state.get("datos")
    analisis = state.get("analisis")

    # La decisión normal es del LLM; estas verificaciones evitan cerrar
    # sin pruebas suficientes o aceptar un cálculo inconsistente.
    if siguiente == "FINISH" and not datos:
        siguiente = "investigador"
    elif siguiente == "FINISH" and not analisis:
        siguiente = "analista"
    elif siguiente == "FINISH" and datos and analisis:
        esperado = (datos["pro"] - datos["basico"]) * 12
        if abs(analisis["ahorro_anual"] - esperado) > 0.01:
            siguiente = "analista"

    paso = state.get("pasos", 0) + 1
    descripcion = f"Supervisor (paso {paso}): {siguiente}"
    return {
        "siguiente": siguiente,
        "respuesta": decision.respuesta if siguiente == "FINISH" else "",
        "pasos": paso,
        "traza": state.get("traza", []) + [descripcion],
    }


def decidir_ruta(state: Estado) -> Literal["investigador", "analista", "FINISH"]:
    """Arista condicional que utiliza la elección del supervisor."""
    return state["siguiente"]


def crear_grafo():
    grafo = StateGraph(Estado)
    grafo.add_node("supervisor", supervisor)
    grafo.add_node("investigador", investigador)
    grafo.add_node("analista", analista)
    grafo.add_edge(START, "supervisor")
    grafo.add_conditional_edges("supervisor", decidir_ruta, {
        "investigador": "investigador",
        "analista": "analista",
        "FINISH": END,
    })
    grafo.add_edge("investigador", "supervisor")
    grafo.add_edge("analista", "supervisor")
    return grafo.compile()


async def main() -> None:
    pregunta = " ".join(sys.argv[1:]) or (
        "¿Cuánto cuestan los planes Básico y Pro de NubeDemo "
        "y cuánto ahorraría en un año eligiendo Básico?"
    )
    grafo = crear_grafo()
    resultado = await grafo.ainvoke({
        "messages": [HumanMessage(content=pregunta)],
        "datos": None,
        "analisis": None,
        "siguiente": "investigador",
        "respuesta": "",
        "pasos": 0,
        "traza": [],
    }, config={"recursion_limit": 10})
    print("\nPregunta:", pregunta)
    print("\n--- Flujo de delegación ---")
    for linea in resultado["traza"]:
        print(linea)
    print("\nRespuesta:", resultado.get("respuesta", "No se obtuvo una respuesta."))
    Path("traza.json").write_text(json.dumps({
        "pregunta": pregunta,
        "pasos": resultado["traza"],
        "respuesta": resultado.get("respuesta", ""),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nTraza guardada en traza.json")


if __name__ == "__main__":
    asyncio.run(main())
