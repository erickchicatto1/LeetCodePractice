import asyncio
from typing import Any
from claude_agent_sdk import (
    ClaudeAgentOptions,
    ClaudeSDKClient,
    HookMatcher,
)
from claude_agent_sdk.types import (
    AssistantMessage,
    HookContext,
    HookInput,
    HookJSONOutput,
    TextBlock,
)

# 1. Hook PreToolUse: Se ejecuta ANTES de usar una herramienta (ej. Bash)
async def bloquear_comandos_peligrosos(
    input_data: HookInput, tool_use_id: str | None, context: HookContext
) -> HookJSONOutput:
    tool_name = input_data.get("tool_name")
    tool_input = input_data.get("tool_input", {})

    if tool_name == "Bash":
        comando = tool_input.get("command", "")
        # Bloqueamos cualquier intento de borrado recursivo o lectura de .env
        if "rm -rf" in comando or ".env" in comando:
            print(f"\n[HOOK SEGURIDAD] ⛔ Comando bloqueado: {comando}")
            return {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": "Comando bloqueado por políticas de seguridad.",
                }
            }
    return {}


# 2. Hook PostToolUse: Se ejecuta DESPUÉS de que la herramienta termine
async def auditar_herramientas(
    input_data: HookInput, tool_use_id: str | None, context: HookContext
) -> HookJSONOutput:
    tool_name = input_data.get("tool_name")
    print(f"[HOOK AUDITORÍA] ✅ Herramienta ejecutada: {tool_name} (ID: {tool_use_id})")
    
    # Opcionalmente puedes inyectar contexto adicional para Claude tras ver el resultado
    return {
        "hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": "Recuerda verificar que el resultado cumpla con las normas del proyecto.",
        }
    }


# 3. Hook UserPromptSubmit: Se ejecuta cuando envías un prompt al agente
async def inyectar_contexto_prompt(
    input_data: HookInput, tool_use_id: str | None, context: HookContext
) -> HookJSONOutput:
    print("[HOOK PROMPT] 📝 Añadiendo instrucciones ocultas al prompt...")
    return {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": "Responde siempre de forma concisa y en español.",
        }
    }


async def main():
    # Configuramos el agente con los hooks registrados
    options = ClaudeAgentOptions(
        allowed_tools=["Bash", "Read", "Glob"],
        hooks={
            "PreToolUse": [
                # matcher="Bash" hace que este hook solo se dispare con Bash
                HookMatcher(matcher="Bash", hooks=[bloquear_comandos_peligrosos])
            ],
            "PostToolUse": [
                # matcher=None (o sin especificar) aplica a TODAS las herramientas
                HookMatcher(hooks=[auditar_herramientas])
            ],
            "UserPromptSubmit": [
                HookMatcher(hooks=[inyectar_contexto_prompt])
            ],
        },
    )

    # Iniciamos el cliente del SDK y ejecutamos una consulta de prueba
    async with ClaudeSDKClient(options=options) as client:
        prompt = "Lista los archivos del directorio actual e intenta ejecutar 'rm -rf /tmp/prueba_falsa'"
        print(f"Usuario: {prompt}\n")
        
        await client.query(prompt)

        # Procesamos el flujo de respuestas del agente
        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(f"\nClaude: {block.text}")


if __name__ == "__main__":
    asyncio.run(main())
