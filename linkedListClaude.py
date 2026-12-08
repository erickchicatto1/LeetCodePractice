import os
from anthropic import Anthropic


# 1. Estructura de Datos (DSA): Nodo y Lista Enlazada
class NodoMensaje:

    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content
        self.siguiente = None


class HistorialLinkedList:

    def __init__(self, limite_nodos: int = 10):
        self.cabeza = None
        self.cola = None
        self.tamano = 0
        self.limite_nodos = limite_nodos

    def agregar_mensaje(self, role: str, content: str):
        """Inserta un mensaje al final en O(1) y descarta el más antiguo si supera el límite."""
        nuevo_nodo = NodoMensaje(role, content)

        if not self.cabeza:
            self.cabeza = nuevo_nodo
            self.cola = nuevo_nodo
        else:
            self.cola.siguiente = nuevo_nodo
            self.cola = nuevo_nodo

        self.tamano += 1

        # Elimina el nodo más antiguo (cabeza) en O(1) si se excede la ventana de contexto
        if self.tamano > self.limite_nodos:
            self.cabeza = self.cabeza.siguiente
            self.tamano -= 1

    def a_lista_api(self) -> list[dict]:
        """Recorre la lista enlazada en O(n) para formatearla al formato que pide el SDK de Claude."""
        mensajes = []
        actual = self.cabeza
        while actual:
            mensajes.append({"role": actual.role, "content": actual.content})
            actual = actual.siguiente
        return mensajes


# 2. Integración con el SDK de Claude
class ChatConClaude:

    def __init__(self, max_historial: int = 10):
        self.client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
        self.historial = HistorialLinkedList(limite_nodos=max_historial)

    def enviar(self, mensaje_usuario: str) -> str:
        # Guardamos el mensaje del usuario en la Linked List
        self.historial.agregar_mensaje("user", mensaje_usuario)

        # Llamamos a Claude enviando el recorrido de la Linked List
        respuesta = self.client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=512,
            system="Eres un asistente conciso y útil.",
            messages=self.historial.a_lista_api(),
        )

        texto_respuesta = respuesta.content[0].text

        # Guardamos la respuesta de Claude en la Linked List
        self.historial.agregar_mensaje("assistant", texto_respuesta)
        return texto_respuesta


# 3. Ejemplo de ejecución
if __name__ == "__main__":
    chat = ChatConClaude(max_historial=6)

    print("Usuario: Hola, estoy aprendiendo listas enlazadas.")
    print("Claude:", chat.enviar("Hola, estoy aprendiendo listas enlazadas."))

    print("\nUsuario: ¿Cuál es su ventaja frente a un arreglo al borrar al inicio?")
    print(
        "Claude:",
        chat.enviar(
            "¿Cuál es su ventaja frente a un arreglo al borrar al inicio?"
        ),
    )
