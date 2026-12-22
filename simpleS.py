import boto3
from botocore.exceptions import ClientError

# Inicializar el cliente de S3
# Si no pasas credenciales aquí, boto3 buscará automáticamente en ~/.aws/credentials o variables de entorno
s3_client = boto3.client('s3', region_name='us-east-1')

NOMBRE_BUCKET = 'mi-bucket-de-ejemplo-123'

# 1. SUBIR UN ARCHIVO
def subir_archivo(ruta_local, nombre_en_s3):
    try:
        s3_client.upload_file(ruta_local, NOMBRE_BUCKET, nombre_en_s3)
        print(f"✅ Archivo '{ruta_local}' subido como '{nombre_en_s3}'.")
    except ClientError as e:
        print(f"❌ Error al subir: {e}")

# 2. LISTAR ARCHIVOS DEL BUCKET
def listar_archivos():
    try:
        respuesta = s3_client.list_objects_v2(Bucket=NOMBRE_BUCKET)
        if 'Contents' in respuesta:
            print("📂 Archivos en el bucket:")
            for obj in respuesta['Contents']:
                print(f" - {obj['Key']} (Tamaño: {obj['Size']} bytes)")
        else:
            print("El bucket está vacío.")
    except ClientError as e:
        print(f"❌ Error al listar: {e}")

# 3. DESCARGAR UN ARCHIVO
def descargar_archivo(nombre_en_s3, ruta_destino):
    try:
        s3_client.download_file(NOMBRE_BUCKET, nombre_en_s3, ruta_destino)
        print(f"✅ Archivo '{nombre_en_s3}' descargado en '{ruta_destino}'.")
    except ClientError as e:
        print(f"❌ Error al descargar: {e}")

# 4. ELIMINAR UN ARCHIVO
def eliminar_archivo(nombre_en_s3):
    try:
        s3_client.delete_object(Bucket=NOMBRE_BUCKET, Key=nombre_en_s3)
        print(f"🗑️ Archivo '{nombre_en_s3}' eliminado.")
    except ClientError as e:
        print(f"❌ Error al eliminar: {e}")

# --- EJEMPLO DE USO ---
if __name__ == '__main__':
    # Asegúrate de que 'documento.txt' exista en tu carpeta antes de probar
    subir_archivo('documento.txt', 'carpeta_s3/documento.txt')
    listar_archivos()
    descargar_archivo('carpeta_s3/documento.txt', 'documento_descargado.txt')
    # eliminar_archivo('carpeta_s3/documento.txt')
