import asyncio
import os
from anthropic import AsyncAnthropic

# Inicializa el cliente asíncrono usando tu variable de entorno
client = AsyncAnthropic(
    api_key=os.environ.get("ANTHROPIC_API_KEY"),
)


async def chat_interactivo() -> None:
    historial_mensajes = []
    print(
        "Chat iniciado con Claude. Escribe 'salir' para terminar la"
        " conversación.\n"
    )

    while True:
        # Captura tu entrada desde la consola
        usuario_input = input("Tú: ")

        if usuario_input.strip().lower() in ["salir", "exit", "quit"]:
            print("Conversación finalizada.")
            break

        if not usuario_input.strip():
            continue

        # Agrega tu mensaje al historial
        historial_mensajes.append({"role": "user", "content": usuario_input})

        try:
            # Llama a la API pasando todo el historial para mantener el contexto
            message = await client.messages.create(
                max_tokens=1024,
                messages=historial_mensajes,
                model="claude-opus-5-5",
            )

            # Extrae el texto limpio de la respuesta
            respuesta_texto = message.content[0].text
            print(f"\nClaude: {respuesta_texto}\n")

            # Guarda la respuesta de Claude en el historial
            historial_mensajes.append(
                {"role": "assistant", "content": respuesta_texto}
            )

        except Exception as e:
            print(f"\nOcurrió un error al conectar con la API: {e}\n")
            # Elimina el último mensaje del usuario si falló la petición
            historial_mensajes.pop()


if __name__ == "__main__":
    asyncio.run(chat_interactivo())
