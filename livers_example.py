from pxr import Sdf, Usd, UsdGeom


def demostrar_liverps():
  # 1. Crear el Stage principal en memoria
  stage = Usd.Stage.CreateInMemory()
  root_layer = stage.GetRootLayer()

  # --- PREPARAR ARCHIVOS EXTERNOS PARA REFERENCE Y PAYLOAD ---
  ref_layer = Sdf.Layer.CreateAnonymous("referencia.usda")
  ref_stage = Usd.Stage.Open(ref_layer)
  ref_sphere = UsdGeom.Sphere.Define(ref_stage, "/AssetSphere")
  ref_sphere.GetRadiusAttr().Set(4.0)  # Opinión desde Reference (R)
  ref_stage.SetDefaultPrim(ref_sphere.GetPrim())

  pay_layer = Sdf.Layer.CreateAnonymous("payload.usda")
  pay_stage = Usd.Stage.Open(pay_layer)
  pay_sphere = UsdGeom.Sphere.Define(pay_stage, "/PayloadSphere")
  pay_sphere.GetRadiusAttr().Set(3.0)  # Opinión desde Payload (P)
  pay_stage.SetDefaultPrim(pay_sphere.GetPrim())

  # --- CLASES BASE PARA INHERITS Y SPECIALIZES ---
  # Clase para Specializes (S - El más débil)
  spec_class = stage.CreateClassPrim("/_BaseSpecializes")
  UsdGeom.Sphere(spec_class).GetRadiusAttr().Set(2.0)

  # Clase para Inherits (I - Muy fuerte)
  inh_class = stage.CreateClassPrim("/_BaseInherits")
  UsdGeom.Sphere(inh_class).GetRadiusAttr().Set(6.0)

  # --- PRIM PRINCIPAL QUE COMBINA LOS ARCOS ---
  mi_esfera = UsdGeom.Sphere.Define(stage, "/MiEsfera")
  prim = mi_esfera.GetPrim()

  # Aplicar Specializes (S) -> Valor: 2.0
  prim.GetSpecializes().AddSpecialize("/_BaseSpecializes")

  # Aplicar Payload (P) -> Valor: 3.0
  prim.GetPayloads().AddPayload(pay_layer.identifier)

  # Aplicar Reference (R) -> Valor: 4.0
  prim.GetReferences().AddReference(ref_layer.identifier)

  # Aplicar VariantSet (V) -> Valor: 5.0
  vset = prim.GetVariantSets().AddVariantSet("TamanoVariant")
  vset.AddVariant("Grande")
  vset.SetVariantSelection("Grande")
  with vset.GetVariantEditContext():
    mi_esfera.GetRadiusAttr().Set(5.0)

  # Aplicar Inherits (I) -> Valor: 6.0
  prim.GetInherits().AddInherit("/_BaseInherits")

  # Aplicar Local (L - El más fuerte) -> Valor: 7.0
  # (Si comentas esta línea, ganará Inherits con 6.0)
  mi_esfera.GetRadiusAttr().Set(7.0)

  # --- APLICAR RELOCATES (E) ---
  # rElocates mueve un prim en la jerarquía sin destruir referencias
  xform_padre = UsdGeom.Xform.Define(stage, "/Contenedor")
  UsdGeom.Sphere.Define(stage, "/Contenedor/HijoOriginal")
  # Redirigimos /Contenedor/HijoOriginal hacia /Contenedor/HijoRelocalizado en la capa raíz
  root_layer.relocates = {
      Sdf.Path("/Contenedor/HijoOriginal"): Sdf.Path(
          "/Contenedor/HijoRelocalizado"
      )
  }

  # --- VERIFICACIÓN DE RESULTADOS ---
  radius_final = mi_esfera.GetRadiusAttr().Get()
  print(f"Valor resuelto del radio en /MiEsfera: {radius_final}")

  # Inspeccionar el historial de composición (Pila de propiedades)
  print("\nOrden de fuerza encontrado para el atributo 'radius':")
  pila = mi_esfera.GetRadiusAttr().GetPropertyStack(Usd.TimeCode.Default())
  for spec in pila:
    print(f" - Capa: {spec.layer.identifier} | Ruta: {spec.path}")

  # Imprimir el archivo USDA resultante para ver la sintaxis generada
  print("\n--- Contenido USDA generado ---")
  print(root_layer.ExportToString())


if __name__ == "__main__":
  demostrar_liverps()
