import matplotlib.pyplot as plt
import numpy as np


class SimuladorLiDAR:

    def __init__(
        self,
        pos_sensor,
        rango_max=15.0,
        num_rayos=180,
        fov=360,
        ruido_std=0.05,
    ):
        """
        Inicializa el sensor LiDAR.
        :param pos_sensor: Tupla (x, y) con la posición del sensor.
        :param rango_max: Distancia máxima que alcanza el láser (en metros).
        :param num_rayos: Cantidad de haces láser emitidos por escaneo.
        :param fov: Campo de visión (Field of View) en grados.
        :param ruido_std: Desviación estándar del ruido de medición (en metros).
        """
        self.pos = np.array(pos_sensor, dtype=float)
        self.rango_max = rango_max
        self.num_rayos = num_rayos
        self.fov = np.radians(fov)
        self.ruido_std = ruido_std
        self.velocidad_luz = 299792458.0  # m/s

    def interseccion_rayo_segmento(self, origen, direccion, p1, p2):
        """
        Calcula la intersección entre un rayo y un segmento de pared (álgebra vectorial).
        Retorna la distancia al punto de impacto o None si no hay choque.
        """
        v1 = origen - p1
        v2 = p2 - p1
        v3 = np.array([-direccion[1], direccion[0]])

        dot = np.dot(v2, v3)
        if abs(dot) < 1e-8:
            return None  # El rayo y la pared son paralelos

        t1 = np.cross(v2, v1) / dot
        t2 = np.dot(v1, v3) / dot

        # t1 >= 0 asegura que el impacto está frente al láser
        # 0 <= t2 <= 1 asegura que el impacto ocurre dentro de los límites de la pared
        if t1 >= 0.0 and 0.0 <= t2 <= 1.0:
            return t1
        return None

    def escanear(self, obstaculos):
        """
        Simula un barrido completo del LiDAR.
        :param obstaculos: Lista de segmentos definidos por pares de puntos [(p1, p2), ...].
        """
        angulos = np.linspace(-self.fov / 2, self.fov / 2, self.num_rayos)
        puntos_detectados = []
        distancias_medidas = []
        tiempos_vuelo = []

        for angulo in angulos:
            direccion = np.array([np.cos(angulo), np.sin(angulo)])
            dist_minima = self.rango_max

            # Evaluar choque contra cada pared del entorno
            for p1, p2 in obstaculos:
                dist = self.interseccion_rayo_segmento(
                    self.pos, direccion, np.array(p1), np.array(p2)
                )
                if dist is not None and dist < dist_minima:
                    dist_minima = dist

            # Si el láser chocó con algo dentro de su rango máximo
            if dist_minima < self.rango_max:
                # 1. Física: Calcular el Tiempo de Vuelo (ida y vuelta)
                tof = (2 * dist_minima) / self.velocidad_luz

                # 2. Sensor real: Agregar error/ruido gaussiano a la medición
                ruido = np.random.normal(0, self.ruido_std)
                dist_con_ruido = np.clip(dist_minima + ruido, 0, self.rango_max)

                # 3. Reconstruir coordenada (x, y) a partir de la distancia medida
                punto_impacto = self.pos + direccion * dist_con_ruido

                puntos_detectados.append(punto_impacto)
                distancias_medidas.append(dist_con_ruido)
                tiempos_vuelo.append(tof)

        return (
            np.array(puntos_detectados),
            np.array(distancias_medidas),
            np.array(tiempos_vuelo),
        )


# ==========================================
# EJEMPLO DE USO Y VISUALIZACIÓN
# ==========================================

# 1. Definir el entorno (paredes como segmentos [(x1, y1), (x2, y2)])
paredes = [
    [(-6, -6), (6, -6)],  # Pared inferior
    [(6, -6), (6, 6)],  # Pared derecha
    [(6, 6), (-6, 6)],  # Pared superior
    [(-6, 6), (-6, -6)],  # Pared izquierda
    [(1, 1), (4, 1)],  # Obstáculo interno 1
    [(4, 1), (4, 4)],  # Obstáculo interno 2
    [(-4, -1), (-2, -4)],  # Obstáculo diagonal
]

# 2. Instanciar el LiDAR en el centro (0,0)
lidar = SimuladorLiDAR(
    pos_sensor=(0, 0), rango_max=10.0, num_rayos=120, fov=360, ruido_std=0.04
)

# 3. Ejecutar el escaneo
puntos, distancias, tofs = lidar.escanear(paredes)

# Mostrar un dato físico de ejemplo en consola
if len(tofs) > 0:
    print(f"Ejemplo Rayo 0 -> Distancia: {distancias[0]:.2f} m | Tiempo de vuelo: {tofs[0]*1e9:.2f} nanosegundos")

# 4. Graficar los resultados
plt.figure(figsize=(8, 8))

# Dibujar las paredes reales
for p1, p2 in paredes:
    plt.plot([p1[0], p2[0]], [p1[1], p2[1]], "k-", linewidth=2)

# Dibujar los haces láser y los puntos detectados (nube de puntos)
if len(puntos) > 0:
    for punto in puntos:
        plt.plot(
            [lidar.pos[0], punto[0]],
            [lidar.pos[1], punto[1]],
            "r-",
            alpha=0.15,
        )
    plt.scatter(
        puntos[:, 0],
        puntos[:, 1],
        color="red",
        s=15,
        label="Nube de puntos (LiDAR)",
    )

# Dibujar el sensor
plt.scatter(
    lidar.pos[0], lidar.pos[1], color="blue", s=100, zorder=5, label="Sensor LiDAR"
)

plt.title("Simulación Física de Sensor LiDAR 2D")
plt.xlabel("X (metros)")
plt.ylabel("Y (metros)")
plt.legend()
plt.grid(True)
plt.axis("equal")
plt.show()
