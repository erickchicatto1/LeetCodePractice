import asyncio
from claude_agent_sdk import query, AssistantMessage, ClaudeAgentOptions

async def main():
    options = ClaudeAgentOptions(
        # Limita las herramientas si solo quieres lectura/análisis
        allowed_tools=["Read", "Glob", "Grep"],
        system_prompt="Responde de forma clara y concisa en español.",
    )

    async for message in query(
        prompt="Resume qué hace el código en este directorio.",
        options=options,
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if hasattr(block, "text"):
                    print(block.text)

if __name__ == "__main__":
    asyncio.run(main())
