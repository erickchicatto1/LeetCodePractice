import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions

async def main():
    options = ClaudeAgentOptions(
        system_prompt="Eres un asistente técnico directo y claro. Responde en español.",
        allowed_tools=["Read", "Glob", "Grep"],
        max_turns=5,
    )

    prompt = "Revisa los archivos del directorio actual y dime qué hace este proyecto."

    async for message in query(prompt=prompt, options=options):
        if hasattr(message, "result"):
            print("\nResultado final:\n", message.result)
        elif hasattr(message, "content"):
            for block in message.content:
                if getattr(block, "type", None) == "text":
                    print(block.text, end="", flush=True)

if __name__ == "__main__":
    asyncio.run(main())
