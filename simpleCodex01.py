import { Codex } from "@openai/codex-sdk";

async function main() {
  // 1. Inicializar el cliente de Codex
  const codex = new Codex();

  // 2. Iniciar un hilo de trabajo (mantiene el contexto de la conversación)
  const thread = codex.startThread();

  console.log("Analizando el proyecto...");

  // 3. Ejecutar una instrucción y esperar el resultado final
  const turn = await thread.run(
    "Revisa los archivos del directorio actual, identifica qué hace el proyecto y propón mejoras."
  );

  console.log("Respuesta de Codex:\n", turn.finalResponse);

  // 4. Continuar en el mismo hilo con una tarea de seguimiento
  const followUp = await thread.run(
    "Crea un archivo README.md resumiendo lo que encontraste."
  );

  console.log("\nTarea completada:\n", followUp.finalResponse);
}

main().catch(console.error);
