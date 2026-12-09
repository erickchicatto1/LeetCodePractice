from collections import defaultdict, deque
import heapq
import os
from pxr import Gf, Sdf, Usd, UsdGeom


class USDSceneEngine:
    """Motor de escena OpenUSD con Estructuras de Datos (Árboles, Grafos, Heaps)

    y lógica de validación/prioridad.
    """

    def __init__(self, ruta_principal: str):
        self.ruta_principal = ruta_principal
        self.stage = (
            Usd.Stage.Open(ruta_principal)
            if os.path.exists(ruta_principal)
            else Usd.Stage.CreateNew(ruta_principal)
        )
        UsdGeom.SetStageUpAxis(self.stage, UsdGeom.Tokens.y)
        self.root_layer = self.stage.GetRootLayer()

        # DSA 1: Hash Map para búsqueda O(1) de capas y prims registrados
        self.indice_prims: dict[str, Usd.Prim] = {}
        self.indice_capas: dict[str, Sdf.Layer] = {}

        # DSA 2: Grafo de dependencias entre capas (Adjacency List)
        self.grafo_capas: dict[str, list[str]] = defaultdict(list)

        # DSA 3: Pila (Stack) para historial de acciones (Undo)
        self.historial_acciones: list[tuple] = []

        # DSA 4: Cola de prioridad (Min-Heap) para tareas de transformación pendientes
        self.cola_tareas: list[tuple[int, str, tuple]] = []

    # ==========================================
    # LÓGICA DE ESCENA Y VALIDACIÓN
    # ==========================================
    def agregar_objeto(
        self, ruta_prim: str, tipo: str = "Sphere", posicion=(0.0, 0.0, 0.0)
    ):
        """Crea un Prim validando que no exista colisión espacial exacta."""
        if not ruta_prim.startswith("/"):
            raise ValueError(f"La ruta '{ruta_prim}' debe iniciar con '/'")

        # Lógica: Evitar superposición exacta con objetos ya indexados
        for ruta_existente, prim in self.indice_prims.items():
            pos_existente = self._obtener_posicion(prim)
            if pos_existente == Gf.Vec3d(*posicion):
                print(
                    f"[Lógica] Advertencia: '{ruta_prim}' colisiona en {posicion} con '{ruta_existente}'. Desplazando +2 en X."
                )
                posicion = (posicion[0] + 2.0, posicion[1], posicion[2])

        if tipo == "Sphere":
            geom = UsdGeom.Sphere.Define(self.stage, ruta_prim)
            geom.GetRadiusAttr().Set(1.0)
        elif tipo == "Cube":
            geom = UsdGeom.Cube.Define(self.stage, ruta_prim)
            geom.GetSizeAttr().Set(2.0)
        else:
            raise ValueError(f"Tipo de geometría no soportado: {tipo}")

        xform = UsdGeom.Xformable(geom)
        xform.AddTranslateOp().Set(Gf.Vec3d(*posicion))

        prim = geom.GetPrim()
        self.indice_prims[ruta_prim] = prim
        self.historial_acciones.append(("CREAR", ruta_prim, None))
        return prim

    def _obtener_posicion(self, prim: Usd.Prim) -> Gf.Vec3d:
        xform = UsdGeom.Xformable(prim)
        for op in xform.GetOrderedXformOps():
            if op.GetOpType() == UsdGeom.XformOp.TypeTranslate:
                return op.Get()
        return Gf.Vec3d(0, 0, 0)

    # ==========================================
    # DSA 1: RECORRIDO DE ÁRBOL (DFS) EN EL STAGE
    # ==========================================
    def buscar_por_tipo_dfs(self, tipo_buscado: str) -> list[str]:
        """Recorre el árbol de Prims usando Depth-First Search (DFS) iterativo."""
        resultados = []
        pila = [self.stage.GetPseudoRoot()]

        while pila:
            nodo_actual = pila.pop()
            if nodo_actual.GetTypeName() == tipo_buscado:
                resultados.append(str(nodo_actual.GetPath()))

            # Agregar hijos en orden inverso para mantener el orden natural
            hijos = list(nodo_actual.GetChildren())
            for hijo in reversed(hijos):
                pila.append(hijo)

        return resultados

    # ==========================================
    # DSA 2: GRAFO Y ORDENAMIENTO TOPOLÓGICO (LAYERS)
    # ==========================================
    def registrar_dependencia_capa(
        self, capa_padre: str, capa_dependiente: str
    ):
        """Define que 'capa_dependiente' requiere que 'capa_padre' se evalúe primero."""
        for ruta in (capa_padre, capa_dependiente):
            if ruta not in self.indice_capas:
                self.indice_capas[ruta] = (
                    Sdf.Layer.Open(ruta)
                    if os.path.exists(ruta)
                    else Sdf.Layer.CreateNew(ruta)
                )
                self.indice_capas[ruta].Save()

        self.grafo_capas[capa_padre].append(capa_dependiente)

    def resolver_orden_capas(self) -> list[str]:
        """Algoritmo de Kahn (Ordenamiento Topológico) para aplicar las sublayers

        al Stage sin conflictos ni ciclos.
        """
        grado_entrada = {nodo: 0 for nodo in self.indice_capas}
        for nodo in self.grafo_capas:
            for vecino in self.grafo_capas[nodo]:
                grado_entrada[vecino] += 1

        cola = deque([n for n, grado in grado_entrada.items() if grado == 0])
        orden_final = []

        while cola:
            actual = cola.popleft()
            orden_final.append(actual)
            for vecino in self.grafo_capas[actual]:
                grado_entrada[vecino] -= 1
                if grado_entrada[vecino] == 0:
                    cola.append(vecino)

        if len(orden_final) != len(self.indice_capas):
            raise RuntimeError(
                "Error de Lógica: Se detectó un ciclo de dependencias entre capas."
            )

        # En USD, subLayerPaths[0] tiene la mayor prioridad (sobrescribe a los siguientes)
        self.root_layer.subLayerPaths.clear()
        for ruta_capa in reversed(orden_final):
            self.root_layer.subLayerPaths.append(f"./{ruta_capa}")

        return orden_final

    # ==========================================
    # DSA 3: COLA DE PRIORIDAD (HEAP) PARA EDICIONES
    # ==========================================
    def encolar_transformacion(
        self, prioridad: int, ruta_prim: str, nueva_pos: tuple
    ):
        """Agrega una transformación a una Min-Heap (1 = máxima prioridad)."""
        heapq.heappush(self.cola_tareas, (prioridad, ruta_prim, nueva_pos))

    def procesar_tareas(self, ruta_capa_destino: str):
        """Ejecuta las transformaciones en estricto orden de prioridad."""
        capa = self.indice_capas[ruta_capa_destino]
        with Usd.EditContext(self.stage, capa):
            while self.cola_tareas:
                prioridad, ruta_prim, nueva_pos = heapq.heappop(
                    self.cola_tareas
                )
                prim_actual = self.indice_prims.get(ruta_prim)
                pos_anterior = (
                    tuple(self._obtener_posicion(prim_actual))
                    if prim_actual
                    else (0, 0, 0)
                )

                # Guardar estado previo en la pila de Undo
                self.historial_acciones.append(
                    ("MOVER", ruta_prim, pos_anterior, ruta_capa_destino)
                )

                over_prim = self.stage.OverridePrim(ruta_prim)
                xform = UsdGeom.Xformable(over_prim)
                xform.ClearXformOpOrder()
                xform.AddTranslateOp().Set(Gf.Vec3d(*nueva_pos))
                print(
                    f"[Heap Prioridad {prioridad}] Movido {ruta_prim} -> {nueva_pos}"
                )

        capa.Save()

    # ==========================================
    # DSA 4: PILA (STACK) PARA UNDO / DESHACER
    # ==========================================
    def deshacer_ultima_accion(self):
        """Revierte la última operación registrada en la pila LIFO."""
        if not self.historial_acciones:
            print("[Undo] No hay acciones para deshacer.")
            return

        accion = self.historial_acciones.pop()
        tipo = accion[0]

        if tipo == "CREAR":
            _, ruta_prim, _ = accion
            self.stage.RemovePrim(ruta_prim)
            self.indice_prims.pop(ruta_prim, None)
            print(f"[Undo] Eliminado Prim: {ruta_prim}")

        elif tipo == "MOVER":
            _, ruta_prim, pos_anterior, ruta_capa = accion
            capa = self.indice_capas[ruta_capa]
            with Usd.EditContext(self.stage, capa):
                over_prim = self.stage.OverridePrim(ruta_prim)
                xform = UsdGeom.Xformable(over_prim)
                xform.ClearXformOpOrder()
                xform.AddTranslateOp().Set(Gf.Vec3d(*pos_anterior))
            capa.Save()
            print(
                f"[Undo] Restaurado {ruta_prim} a su posición anterior: {pos_anterior}"
            )

    def guardar_todo(self):
        self.root_layer.Save()
        print(f"Escena guardada exitosamente en '{self.ruta_principal}'.")


# ==========================================
# EJECUCIÓN DE PRUEBA
# ==========================================
if __name__ == "__main__":
    engine = USDSceneEngine("escena_dsa.usda")

    # 1. Lógica de detección de colisiones al crear objetos
    engine.agregar_objeto("/Mundo/Esfera1", tipo="Sphere", posicion=(0, 0, 0))
    engine.agregar_objeto(
        "/Mundo/Cubo1", tipo="Cube", posicion=(0, 0, 0)
    )  # Detecta colisión y desplaza

    # 2. Búsqueda DFS en el árbol de la escena
    esferas = engine.buscar_por_tipo_dfs("Sphere")
    print("Esferas encontradas vía DFS:", esferas)

    # 3. Grafo de dependencias y Ordenamiento Topológico de Layers
    engine.registrar_dependencia_capa("base_layout.usda", "animacion.usda")
    engine.registrar_dependencia_capa("animacion.usda", "fx_final.usda")
    orden = engine.resolver_orden_capas()
    print("Orden topológico de capas:", orden)

    # 4. Cola de prioridad (Min-Heap) para transformaciones
    engine.encolar_transformacion(
        prioridad=3, ruta_prim="/Mundo/Cubo1", nueva_pos=(0, 5, 0)
    )
    engine.encolar_transformacion(
        prioridad=1, ruta_prim="/Mundo/Esfera1", nueva_pos=(0, 10, 0)
    )
