import numpy as np

def dh_matrix(theta: float, d: float, a: float, alpha: float) -> np.ndarray:
    """Matriz DH estándar (Craig/Siciliano: Rot_z(theta) * Trans_z(d) * Trans_x(a) * Rot_x(alpha))."""
    ct, st = np.cos(theta), np.sin(theta)
    ca, sa = np.cos(alpha), np.sin(alpha)
    return np.array([
        [ct, -st * ca,  st * sa, a * ct],
        [st,  ct * ca, -ct * sa, a * st],
        [0.0,      sa,      ca,      d],
        [0.0,     0.0,     0.0,    1.0],
    ], dtype=float)

def forward_kinematics_dh(dh_table: list[tuple[float, float, float, float]]) -> np.ndarray:
    T = np.eye(4, dtype=float)
    for theta, d, a, alpha in dh_table:
        T = T @ dh_matrix(theta, d, a, alpha)
    return T

# Ejemplo: brazo planar de 2 GDL (L1 = 1.0, L2 = 0.8)
q1, q2 = np.deg2rad(30.0), np.deg2rad(45.0)
L1, L2 = 1.0, 0.8

dh_params = [
    (q1, 0.0, L1, 0.0),
    (q2, 0.0, L2, 0.0),
]

T_0_2 = forward_kinematics_dh(dh_params)
np.set_printoptions(precision=4, suppress=True)
print("T_0_2:\n", T_0_2)
print("Posición (x, y, z):", T_0_2[:3, 3])
