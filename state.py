"""Estado compartido entre los agentes."""
from typing import Literal, TypedDict
from langgraph.graph import MessagesState


class DatosPlanes(TypedDict):
    servicio: str
    basico: float
    pro: float


class ResultadoAnalisis(TypedDict):
    diferencia_mensual: float
    ahorro_anual: float


class Estado(MessagesState):
    datos: DatosPlanes | None
    analisis: ResultadoAnalisis | None
    siguiente: Literal["investigador", "analista", "FINISH"]
    respuesta: str
    pasos: int
    traza: list[str]
