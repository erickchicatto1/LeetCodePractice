import heapq
from google.adk.agents import Agent

# Grafo de ejemplo con pesos (distancias o tiempos)
GRAPH: dict[str, dict[str, int]] = {
    "A": {"B": 4, "C": 2},
    "B": {"A": 4, "C": 5, "D": 10},
    "C": {"A": 2, "B": 5, "E": 3},
    "D": {"B": 10, "E": 4, "Z": 11},
    "E": {"C": 3, "D": 4, "Z": 5},
    "Z": {"D": 11, "E": 5},
}


def shortest_path_dijkstra(start: str, end: str) -> dict:
    """Calcula la ruta más corta entre dos nodos usando el algoritmo de Dijkstra."""
    start = start.upper()
    end = end.upper()

    if start not in GRAPH or end not in GRAPH:
        return {"error": f"Nodo inválido. Nodos disponibles: {list(GRAPH.keys())}"}

    distances = {node: float("inf") for node in GRAPH}
    previous: dict[str, str | None] = {node: None for node in GRAPH}
    distances[start] = 0

    priority_queue: list[tuple[int, str]] = [(0, start)]

    while priority_queue:
        current_dist, current_node = heapq.heappop(priority_queue)

        if current_node == end:
            break

        if current_dist > distances[current_node]:
            continue

        for neighbor, weight in GRAPH[current_node].items():
            new_dist = current_dist + weight
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                previous[neighbor] = current_node
                heapq.heappush(priority_queue, (new_dist, neighbor))

    if distances[end] == float("inf"):
        return {"start": start, "end": end, "reachable": False}

    path: list[str] = []
    curr: str | None = end
    while curr is not None:
        path.append(curr)
        curr = previous[curr]
    path.reverse()

    return {
        "start": start,
        "end": end,
        "reachable": True,
        "total_cost": distances[end],
        "path": path,
    }


root_agent = Agent(
    name="dijkstra_routing_agent",
    model="gemini-2.5-flash",
    description="Calcula rutas óptimas entre nodos usando Dijkstra.",
    instruction=(
        "Eres un asistente de rutas. Cuando el usuario pregunte por la ruta más corta "
        "o el menor costo entre dos puntos, usa siempre la herramienta `shortest_path_dijkstra` "
        "y explica el camino y el costo total."
    ),
    tools=[shortest_path_dijkstra],
)
