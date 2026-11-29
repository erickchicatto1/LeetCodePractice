import asyncio
from agents import Agent, Runner, function_tool

# Reutiliza la lógica de Dijkstra anterior envuelta como herramienta
@function_tool
def calcular_ruta_dijkstra(origen: str, destino: str) -> str:
    """Calcula la ruta más corta entre origen y destino usando Dijkstra."""
    result = shortest_path_dijkstra(origen, destino)
    return str(result)


routing_agent = Agent(
    name="AgenteDijkstra",
    instructions="Usa `calcular_ruta_dijkstra` para responder consultas de rutas óptimas.",
    tools=[calcular_ruta_dijkstra],
)


async def main():
    res = await Runner.run(routing_agent, "¿Cuál es la ruta más corta de A a Z?")
    print(res.final_output)


if __name__ == "__main__":
    asyncio.run(main())
