def evaluar_dfa(cadena):
    # Estado inicial
    estado = "q0"

    for simbolo in cadena:
        # Evaluamos la tupla (estado_actual, simbolo_leido)
        match (estado, simbolo):
            # Transiciones desde q0
            case ("q0", "0"):
                estado = "q0"
            case ("q0", "1"):
                estado = "q1"

            # Transiciones desde q1
            case ("q1", "0"):
                estado = "q0"
            case ("q1", "1"):
                estado = "q1"

            # Manejo de símbolos que no pertenecen al alfabeto
            case _:
                return False

    # Verificamos si terminó en un estado de aceptación
    estados_aceptacion = {"q1"}
    return estado in estados_aceptacion


# --- Pruebas ---
print(evaluar_dfa("101"))  # True (termina en 1)
print(evaluar_dfa("100"))  # False (termina en 0)
print(evaluar_dfa("102"))  # False ('2' no es válido)
