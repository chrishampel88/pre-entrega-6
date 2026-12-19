"""Agente investigador: consulta una pequeña fuente de datos ficticia."""
from langchain_core.tools import tool
from state import Estado


@tool
def buscar_precios(servicio: str) -> dict:
    """Busca los precios mensuales de los planes Básico y Pro de un servicio.

    Usar cuando se necesiten datos de precios. Esta es una base de datos
    simulada para la clase: solo conoce el servicio ficticio NubeDemo.
    Los valores están expresados en pesos argentinos.
    """
    if servicio.lower() != "nubedemo":
        return {"error": f"No encontré precios para {servicio}."}
    return {"servicio": "NubeDemo", "basico": 10000.0, "pro": 16000.0}


async def investigador(state: Estado) -> dict:
    """Consulta la herramienta y deja los datos disponibles para otro agente."""
    # En este ejercicio la fuente de datos está limitada a NubeDemo.
    resultado = await buscar_precios.ainvoke({"servicio": "NubeDemo"})
    if "error" in resultado:
        return {"traza": state.get("traza", []) + [f"Investigador: {resultado['error']}"]}
    mensaje = f"Investigador: buscar_precios(NubeDemo) -> {resultado}"
    return {"datos": resultado, "traza": state.get("traza", []) + [mensaje]}
