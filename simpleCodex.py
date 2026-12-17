from openai_codex import Codex, CodexConfig
from openai_codex.types import Sandbox

def ejecutar_tarea_codex(instruccion: str):
    # Configura el directorio de trabajo (por defecto es la carpeta actual)
    config = CodexConfig(cwd=".")
    
    # Inicializa el cliente (gestiona el subproceso de Codex)
    with Codex(config=config) as codex:
        # Inicia un nuevo hilo de conversación con permisos de lectura/escritura en el proyecto
        hilo = codex.thread_start(sandbox=Sandbox.workspace_write)
        
        print(f"Hilo iniciado (ID: {hilo.id}). Ejecutando tarea...\n")
        
        # Ejecuta un turno y espera a que el agente termine sus acciones
        resultado = hilo.run(instruccion)
        
        # Muestra la respuesta final del asistente
        print("--- Respuesta de Codex ---")
        print(resultado.final_response)

if __name__ == "__main__":
    tarea = "Revisa los archivos de este directorio y crea un script 'hola.py' con una función que valide correos electrónicos."
    ejecutar_tarea_codex(tarea)
