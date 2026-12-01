import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions


async def main():
    prompt = """
    Busca archivos .py en el directorio actual (excluyendo los que empiezan con test_ o agente_),
    crea un archivo de pruebas llamado test_generado.py con pruebas unitarias usando pytest,
    y ejecuta pytest en la terminal para comprobar que todas pasen.
    """

    options = ClaudeAgentOptions(
        system_prompt="Eres un ingeniero de QA en Python. Escribe pruebas claras con pytest y corrige errores si alguna falla.",
        allowed_tools=["Glob", "Read", "Write", "Edit", "Bash"],
        permission_mode="acceptEdits",
    )

    async for message in query(prompt=prompt, options=options):
        if hasattr(message, "result") and message.result:
            print("\n--- Resultado Final ---")
            print(message.result)
        elif hasattr(message, "content"):
            for block in message.content:
                if hasattr(block, "text"):
                    print(block.text)


if __name__ == "__main__":
    asyncio.run(main())
