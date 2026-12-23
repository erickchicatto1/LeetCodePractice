import boto3
from botocore.exceptions import NoCredentialsError, ClientError

# Inicializar el cliente de S3
# Si ya configuraste tus credenciales en el entorno, no necesitas pasarlas aquí
s3 = boto3.client('s3')

BUCKET_NAME = 'nombre-de-tu-bucket'

def subir_archivo(ruta_local, nombre_en_s3):
    """Sube un archivo local a un bucket de S3."""
    try:
        s3.upload_file(ruta_local, BUCKET_NAME, nombre_en_s3)
        print(f"Éxito: '{ruta_local}' subido como '{nombre_en_s3}'.")
    except FileNotFoundError:
        print("Error: El archivo local no fue encontrado.")
    except NoCredentialsError:
        print("Error: No se encontraron credenciales de AWS.")
    except ClientError as e:
        print(f"Error de AWS: {e}")

def descargar_archivo(nombre_en_s3, ruta_destino):
    """Descarga un archivo de S3 a tu computadora."""
    try:
        s3.download_file(BUCKET_NAME, nombre_en_s3, ruta_destino)
        print(f"Éxito: '{nombre_en_s3}' descargado en '{ruta_destino}'.")
    except ClientError as e:
        print(f"Error al descargar: {e}")

def listar_archivos(prefijo=""):
    """Lista los archivos dentro del bucket (opcionalmente filtrando por carpeta/prefijo)."""
    try:
        respuesta = s3.list_objects_v2(Bucket=BUCKET_NAME, Prefix=prefijo)
        if 'Contents' in respuesta:
            print(f"Archivos en '{BUCKET_NAME}':")
            for objeto in respuesta['Contents']:
                print(f" - {objeto['Key']} ({objeto['Size']} bytes)")
        else:
            print("El bucket o carpeta está vacío.")
    except ClientError as e:
        print(f"Error al listar: {e}")

def eliminar_archivo(nombre_en_s3):
    """Elimina un archivo del bucket."""
    try:
        s3.delete_object(Bucket=BUCKET_NAME, Key=nombre_en_s3)
        print(f"Éxito: '{nombre_en_s3}' eliminado.")
    except ClientError as e:
        print(f"Error al eliminar: {e}")

# --- Ejemplo de uso ---
if __name__ == '__main__':
    # 1. Subir un archivo (ej. un CSV o imagen)
    # subir_archivo('datos_locales.csv', 'carpeta_destino/datos.csv')
    
    # 2. Listar archivos dentro de una carpeta específica
    listar_archivos(prefijo='carpeta_destino/')
    
    # 3. Descargar el archivo
    # descargar_archivo('carpeta_destino/datos.csv', 'datos_descargados.csv')
    
    # 4. Eliminar el archivo
    # eliminar_archivo('carpeta_destino/datos.csv')
