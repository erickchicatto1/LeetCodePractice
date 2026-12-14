import anthropic
import json

# Inicializa el cliente (lee automáticamente ANTHROPIC_API_KEY del entorno)
client = anthropic.Anthropic()

# 1. Define la función real en Python que quieres que Claude pueda ejecutar
def obtener_clima(ubicacion: str, unidad: str = "celsius") -> str:
    """Simula la consulta a una API del clima."""
    # Aquí iría tu lógica real (ej. llamada a OpenWeather, consulta a BD, etc.)
    datos_simulados = {
        "ciudad de mexico": {"temperatura": 22, "condicion": "Parcialmente nublado"},
        "guadalajara": {"temperatura": 26, "condicion": "Soleado"},
        "madrid": {"temperatura": 18, "condicion": "Despejado"},
    }
    
    info = datos_simulados.get(ubicacion.lower(), {"temperatura": 20, "condicion": "Templado"})
    return json.dumps({
        "ubicacion": ubicacion,
        "temperatura": f"{info['temperatura']}° {unidad}",
        "condicion": info["condicion"]
    })

# 2. Define el esquema de la herramienta (JSON Schema) para que Claude la entienda
herramientas = [
    {
        "name": "obtener_clima",
        "description": "Obtiene el clima actual de una ciudad específica.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ubicacion": {
                    "type": "string",
                    "description": "El nombre de la ciudad, por ejemplo: Guadalajara, Jalisco"
                },
                "unidad": {
                    "type": "string",
                    "enum": ["celsius", "fahrenheit"],
                    "description": "La unidad de temperatura (por defecto celsius)"
                }
            },
            "required": ["ubicacion"]
        }
    }
]

def ejecutar_conversacion(pregunta_usuario: str):
    mensajes = [{"role": "user", "content": pregunta_usuario}]
    
    # 3. Primera llamada a Claude enviando el mensaje y las herramientas disponibles
    respuesta = client.messages.create(
        model="claude-sonnet-5-5",
        max_tokens=1024,
        tools=herramientas,
        messages=mensajes
    )

    # 4. Verifica si Claude decidió detenerse para pedir el uso de una herramienta
    if respuesta.stop_reason == "tool_use":
        # Agrega la respuesta de Claude (donde solicita la herramienta) al historial
        mensajes.append({"role": "assistant", "content": respuesta.content})

        # Busca el bloque de tipo 'tool_use' en la respuesta
        bloque_herramienta = next(
            bloque for bloque in respuesta.content if bloque.type == "tool_use"
        )
        
        nombre_herramienta = bloque_herramienta.name
        argumentos = bloque_herramienta.input
        print(f"⚙️ Claude solicitó ejecutar: {nombre_herramienta} con {argumentos}")

        # 5. Ejecuta tu función local en Python
        if nombre_herramienta == "obtener_clima":
            resultado_funcion = obtener_clima(**argumentos)
        else:
            resultado_funcion = json.dumps({"error": "Herramienta no encontrada"})

        # 6. Envía el resultado de vuelta a Claude usando el mismo tool_use_id
        mensajes.append({
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": bloque_herramienta.id,
                    "content": resultado_funcion
                }
            ]
        })

        # 7. Segunda llamada a Claude para que formule la respuesta final con los datos
        respuesta_final = client.messages.create(
            model="claude-sonnet-5-5",
            max_tokens=1024,
            tools=herramientas,
            messages=mensajes
        )
        
        return respuesta_final.content[0].text

    # Si no necesitó herramientas, devuelve su respuesta directa
    return respuesta.content[0].text

# Prueba del código
if __name__ == "__main__":
    print(ejecutar_conversacion("¿Cómo está el clima hoy en Guadalajara?"))
