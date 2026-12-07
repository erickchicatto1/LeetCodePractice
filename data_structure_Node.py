class Nodo:
    def __init__(self, valor):
        self.valor = valor
        self.siguiente = None


class ListaEnlazada:
    def __init__(self):
        self.cabeza = None

    def agregar_al_inicio(self, valor):
        nuevo_nodo = Nodo(valor)
        nuevo_nodo.siguiente = self.cabeza
        self.cabeza = nuevo_nodo

    def mostrar(self):
        actual = self.cabeza
        elementos = []
        while actual:
            elementos.append(str(actual.valor))
            actual = actual.siguiente
        print(" -> ".join(elementos) if elementos else "Lista vacía")


lista = ListaEnlazada()
lista.agregar_al_inicio(10)
lista.agregar_al_inicio(20)
lista.agregar_al_inicio(30)
lista.mostrar()  # Salida: 30 -> 20 -> 10
