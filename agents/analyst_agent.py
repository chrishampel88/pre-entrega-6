"""Agente analista: realiza los cálculos usando los datos investigados."""
from langchain_core.tools import tool
from state import Estado


@tool
def calcular_ahorro(precio_basico: float, precio_pro: float) -> dict:
    """Calcula cuánto se ahorra por mes y por año pagando el plan Básico
    en lugar del Pro, a partir de los precios mensuales de ambos planes.
    """
    diferencia = precio_pro - precio_basico
    return {"diferencia_mensual": diferencia, "ahorro_anual": diferencia * 12}


async def analista(state: Estado) -> dict:
    """Recibe los precios del investigador y calcula el ahorro."""
    datos = state.get("datos")
    if not datos:
        return {"traza": state.get("traza", []) + ["Analista: faltan precios para calcular."]}
    resultado = await calcular_ahorro.ainvoke({
        "precio_basico": datos["basico"],
        "precio_pro": datos["pro"],
    })
    mensaje = f"Analista: calcular_ahorro({datos['basico']}, {datos['pro']}) -> {resultado}"
    return {"analisis": resultado, "traza": state.get("traza", []) + [mensaje]}
