import time
import anthropic

client = anthropic.Anthropic()  # Usa ANTHROPIC_API_KEY del entorno


def crear_lote(prompts: list[tuple[str, str]]) -> str:
    requests = [
        {
            "custom_id": req_id,  # 1-64 chars: letras, números, '-' y '_'
            "params": {
                "model": "claude-sonnet-5-5",
                "max_tokens": 512,
                "messages": [{"role": "user", "content": texto}],
            },
        }
        for req_id, texto in prompts
    ]
    lote = client.messages.batches.create(requests=requests)
    return lote.id


def esperar_y_leer_resultados(batch_id: str, intervalo: int = 30) -> dict[str, str]:
    while True:
        estado = client.messages.batches.retrieve(batch_id)
        if estado.processing_status == "ended":
            break
        time.sleep(intervalo)

    salidas: dict[str, str] = {}
    for item in client.messages.batches.results(batch_id):
        if item.result.type == "succeeded":
            bloque = item.result.message.content[0]
            salidas[item.custom_id] = getattr(bloque, "text", str(bloque))
        else:
            salidas[item.custom_id] = f"[ERROR: {item.result.type}]"
    return salidas


if __name__ == "__main__":
    tareas = [
        ("item_1", "Resume en una frase qué es Python."),
        ("item_2", "Dame tres palabras clave para una base de datos."),
    ]
    batch_id = crear_lote(tareas)
    resultados = esperar_y_leer_resultados(batch_id)
    for custom_id, respuesta in resultados.items():
        print(f"{custom_id}: {respuesta}")
