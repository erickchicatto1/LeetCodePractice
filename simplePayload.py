from pxr import Usd, UsdGeom

# 1. Crear un nuevo escenario principal (Stage)
stage = Usd.Stage.CreateNew("escena_principal.usda")

# 2. Definir una primitiva (Xform) donde se cargará el payload
prim_destino = UsdGeom.Xform.Define(stage, "/Escena/ObjetoConPayload").GetPrim()

# 3. Obtener la interfaz de Payloads de esa primitiva y agregar el archivo externo
payloads = prim_destino.GetPayloads()
payloads.AddPayload(
    assetPath="./modelo_pesado.usd",  # Ruta al archivo USD que contiene la geometría o datos
    primPath="/ModeloRaiz"            # (Opcional) Ruta interna específica dentro del archivo externo
)

# 4. Guardar los cambios en el archivo principal
stage.GetRootLayer().Save()
print("Payload agregado correctamente.")
