"""Nucleo matematico, limites seguros, cinematica DH directa/inversa e interpolacion."""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import yaml

JOINT_NAMES: List[str] = ['waist', 'shoulder', 'elbow', 'wrist', 'gripper']
JOINT_LABELS: Dict[str, str] = {
    'waist': 'Base',
    'shoulder': 'Hombro',
    'elbow': 'Codo',
    'wrist': 'Muneca',
    'gripper': 'Pinza',
}

URDF_LIMITS_DEG: Dict[str, Tuple[float, float]] = {
    'waist': (-150.0, 150.0),
    'shoulder': (-120.0, 120.0),
    'elbow': (-139.0, 139.0),
    'wrist': (-98.0, 103.0),
    'gripper': (-90.0, 90.0),
}

DEFAULT_SAFE_LIMITS_DEG: Dict[str, Tuple[float, float]] = {
    'waist': (-145.0, 145.0),
    'shoulder': (-96.0, 96.0),
    'elbow': (-135.0, 135.0),
    'wrist': (-94.0, 99.0),
    'gripper': (-60.0, 60.0),
}

# Dimensiones geometricas exactas del manipulador Bioloid Phantom X Pincher (m)
L1 = 0.0540  # Base del brazo (arm_base_link) a eje hombro
L2 = 0.0995  # Hombro a codo
L3 = 0.0995  # Codo a muneca
L4 = 0.0835  # Muneca a TCP (end_effector)
KIT_Z_OFFSET = 0.0700  # Altura de base_link -> arm_base_link cuando show_kit:=true

ACT7_CONFIGS: List[Dict[str, Any]] = [
    {'id': 1, 'name': 'Config 1 (Home)', 'deg': [0.0, 0.0, 0.0, 0.0, 0.0]},
    {'id': 2, 'name': 'Config 2', 'deg': [25.0, 25.0, 20.0, -20.0, 0.0]},
    {'id': 3, 'name': 'Config 3', 'deg': [-35.0, 35.0, -30.0, 30.0, 0.0]},
    {'id': 4, 'name': 'Config 4', 'deg': [85.0, -20.0, 55.0, 25.0, 0.0]},
    {'id': 5, 'name': 'Config 5', 'deg': [80.0, -35.0, 55.0, -45.0, 0.0]},
]

DH_TABLE = [
    {'joint': 1, 'name': 'waist', 'theta': 'q1', 'd': L1, 'a': 0.0, 'alpha': -math.pi / 2.0},
    {'joint': 2, 'name': 'shoulder', 'theta': 'q2 - 90°', 'd': 0.0, 'a': L2, 'alpha': 0.0},
    {'joint': 3, 'name': 'elbow', 'theta': 'q3', 'd': 0.0, 'a': L3, 'alpha': 0.0},
    {'joint': 4, 'name': 'wrist', 'theta': 'q4', 'd': 0.0, 'a': L4, 'alpha': 0.0},
]


def resolve_lab5_root() -> Path:
    """Devuelve la ruta raiz de la carpeta Lab 5 sin rutas quemadas de otro usuario."""
    env_root = os.environ.get('LAB5_ROOT')
    if env_root and Path(env_root).is_dir():
        return Path(env_root)

    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / 'pincher_description').is_dir() and (parent / 'choreography').is_dir():
            return parent

    candidate = Path.home() / 'colcon_ws' / 'src' / 'Lab 5'
    if candidate.is_dir():
        return candidate
    return here.parents[2]


LAB5_ROOT: Path = resolve_lab5_root()
SAFE_LIMITS_FILE: Path = LAB5_ROOT / 'results' / 'safe_limits.yaml'


def load_safe_limits() -> Dict[str, Tuple[float, float]]:
    """Carga los limites seguros desde YAML o retorna los valores por defecto."""
    limits = dict(DEFAULT_SAFE_LIMITS_DEG)
    if SAFE_LIMITS_FILE.is_file():
        try:
            data = yaml.safe_load(SAFE_LIMITS_FILE.read_text(encoding='utf-8')) or {}
            for j in JOINT_NAMES:
                if j in data and isinstance(data[j], (list, tuple)) and len(data[j]) == 2:
                    lo, hi = float(data[j][0]), float(data[j][1])
                    u_lo, u_hi = URDF_LIMITS_DEG[j]
                    limits[j] = (max(u_lo, lo), min(u_hi, hi))
        except Exception:
            pass
    return limits


def save_safe_limits(limits: Dict[str, Tuple[float, float]]) -> Dict[str, Tuple[float, float]]:
    """Valida contra topes mecanicos URDF y guarda los limites seguros en YAML."""
    cleaned: Dict[str, List[float]] = {}
    out: Dict[str, Tuple[float, float]] = {}
    for j in JOINT_NAMES:
        u_lo, u_hi = URDF_LIMITS_DEG[j]
        lo, hi = limits.get(j, DEFAULT_SAFE_LIMITS_DEG[j])
        lo = max(u_lo, min(u_hi, float(lo)))
        hi = max(lo, min(u_hi, float(hi)))
        cleaned[j] = [round(lo, 2), round(hi, 2)]
        out[j] = (lo, hi)
    SAFE_LIMITS_FILE.parent.mkdir(parents=True, exist_ok=True)
    SAFE_LIMITS_FILE.write_text(yaml.safe_dump(cleaned, sort_keys=False), encoding='utf-8')
    return out


def check_joint_limits(
    q_deg: Sequence[float],
    names: Optional[Sequence[str]] = None,
    limits: Optional[Dict[str, Tuple[float, float]]] = None,
) -> List[str]:
    """Retorna una lista de mensajes de violacion si algun angulo sale de limites seguros."""
    lim = limits or load_safe_limits()
    joint_list = list(names) if names is not None else JOINT_NAMES[: len(q_deg)]
    violations: List[str] = []
    for name, val in zip(joint_list, q_deg):
        if name not in lim:
            continue
        lo, hi = lim[name]
        if float(val) < lo - 1e-6 or float(val) > hi + 1e-6:
            violations.append(f'{name}: {float(val):.2f}° fuera de [{lo:.1f}°, {hi:.1f}°]')
    return violations


def dh_matrix(theta: float, d: float, a: float, alpha: float) -> np.ndarray:
    """Matriz homogenea estandar Denavit-Hartenberg."""
    ct, st = math.cos(theta), math.sin(theta)
    ca, sa = math.cos(alpha), math.sin(alpha)
    return np.array(
        [
            [ct, -st * ca, st * sa, a * ct],
            [st, ct * ca, -ct * sa, a * st],
            [0.0, sa, ca, d],
            [0.0, 0.0, 0.0, 1.0],
        ],
        dtype=float,
    )


def rotation_to_rpy_deg(R: np.ndarray) -> Tuple[float, float, float]:
    """Extrae (roll, pitch, yaw) en grados usando convencion ZYX (URDF RPY)."""
    sy = math.sqrt(R[0, 0] * R[0, 0] + R[1, 0] * R[1, 0])
    singular = sy < 1e-6
    if not singular:
        roll = math.atan2(R[2, 1], R[2, 2])
        pitch = math.atan2(-R[2, 0], sy)
        yaw = math.atan2(R[1, 0], R[0, 0])
    else:
        roll = math.atan2(-R[1, 2], R[1, 1])
        pitch = math.atan2(-R[2, 0], sy)
        yaw = 0.0
    return math.degrees(roll), math.degrees(pitch), math.degrees(yaw)


def fk_dh(q_deg: Sequence[float], include_kit_offset: bool = False) -> Dict[str, Any]:
    """Cinematica directa por parametros Denavit-Hartenberg estandar.

    Recibe q_deg = [q1, q2, q3, q4] (o 5 elementos incluyendo pinza) en grados.
    Retorna x, y, z (m y mm), roll, pitch, yaw (grados) y matriz T_04.
    """
    q = [math.radians(float(v)) for v in q_deg[:4]]
    while len(q) < 4:
        q.append(0.0)

    A1 = dh_matrix(q[0], L1, 0.0, -math.pi / 2.0)
    A2 = dh_matrix(q[1] - math.pi / 2.0, 0.0, L2, 0.0)
    A3 = dh_matrix(q[2], 0.0, L3, 0.0)
    A4 = dh_matrix(q[3], 0.0, L4, 0.0)

    T01 = A1
    T02 = T01 @ A2
    T03 = T02 @ A3
    T04 = T03 @ A4

    z_off = KIT_Z_OFFSET if include_kit_offset else 0.0
    x = float(T04[0, 3])
    y = float(T04[1, 3])
    z = float(T04[2, 3]) + z_off
    roll, pitch, yaw = rotation_to_rpy_deg(T04[:3, :3])

    q2_deg, q3_deg, q4_deg = (math.degrees(q[1]), math.degrees(q[2]), math.degrees(q[3]))
    pitch_horiz_deg = 90.0 - (q2_deg + q3_deg + q4_deg)

    return {
        'x': x,
        'y': y,
        'z': z,
        'x_mm': x * 1000.0,
        'y_mm': y * 1000.0,
        'z_mm': z * 1000.0,
        'roll': roll,
        'pitch': pitch,
        'yaw': yaw,
        'pitch_horiz_deg': pitch_horiz_deg,
        'p_shoulder': [float(T01[0, 3]), float(T01[1, 3]), float(T01[2, 3]) + z_off],
        'p_elbow': [float(T02[0, 3]), float(T02[1, 3]), float(T02[2, 3]) + z_off],
        'p_wrist': [float(T03[0, 3]), float(T03[1, 3]), float(T03[2, 3]) + z_off],
        'T': T04,
    }


def _wrap_deg(angle_deg: float) -> float:
    return (angle_deg + 180.0) % 360.0 - 180.0


def ik_solve(
    x: float,
    y: float,
    z: float,
    theta_deg: float = 0.0,
    current_q_deg: Optional[Sequence[float]] = None,
    include_kit_offset: bool = False,
    limits_deg: Optional[Dict[str, Tuple[float, float]]] = None,
) -> Dict[str, Any]:
    """Cinematica inversa analitica cerrada para (x, y, z, theta_deg).

    theta_deg es el angulo del efector final respecto al plano horizontal:
      +90° = vertical hacia arriba (HOME)
        0° = horizontal hacia adelante
      -90° = vertical hacia abajo
    """
    lim = limits_deg or load_safe_limits()
    cur = list(current_q_deg[:4]) if current_q_deg is not None else [0.0, 0.0, 0.0, 0.0]

    z_arm = float(z) - (KIT_Z_OFFSET if include_kit_offset else 0.0)
    r = math.hypot(float(x), float(y))
    q1_rad = math.atan2(float(y), float(x)) if r > 1e-9 else math.radians(cur[0])
    q1_deg = _wrap_deg(math.degrees(q1_rad))

    phi_rad = math.radians(90.0 - float(theta_deg))  # phi = q2 + q3 + q4
    rw = r - L4 * math.sin(phi_rad)
    zw = (z_arm - L1) - L4 * math.cos(phi_rad)
    d2 = rw * rw + zw * zw
    cos_q3 = (d2 - L2 * L2 - L3 * L3) / (2.0 * L2 * L3)

    if abs(cos_q3) > 1.0 + 1e-6:
        dist_w = math.sqrt(d2)
        return {
            'reachable': False,
            'reason': (
                f'Punto fuera del espacio de trabajo de la muneca: '
                f'distancia={dist_w * 1000:.1f} mm > alcance brazo {(L2 + L3) * 1000:.1f} mm'
            ),
            'solutions': [],
            'valid_solutions': [],
            'selected': None,
        }

    cos_q3 = max(-1.0, min(1.0, cos_q3))
    candidates: List[Dict[str, Any]] = []
    for sign in (+1.0, -1.0):
        q3_rad = sign * math.acos(cos_q3)
        alpha = math.atan2(L3 * math.sin(q3_rad), L2 + L3 * math.cos(q3_rad))
        q2_rad = math.atan2(rw, zw) - alpha
        q4_rad = phi_rad - q2_rad - q3_rad

        q_sol = [
            round(q1_deg, 3),
            round(_wrap_deg(math.degrees(q2_rad)), 3),
            round(_wrap_deg(math.degrees(q3_rad)), 3),
            round(_wrap_deg(math.degrees(q4_rad)), 3),
        ]
        z_elbow = L1 + L2 * math.cos(math.radians(q_sol[1]))
        violations = check_joint_limits(q_sol, JOINT_NAMES[:4], lim)
        fk_check = fk_dh(q_sol, include_kit_offset=include_kit_offset)
        err_mm = math.sqrt(
            (fk_check['x'] - x) ** 2 + (fk_check['y'] - y) ** 2 + (fk_check['z'] - z) ** 2
        ) * 1000.0
        dist_cur = math.sqrt(sum((a - b) ** 2 for a, b in zip(q_sol, cur)))
        candidates.append(
            {
                'config': '',
                'q_deg': q_sol,
                'z_elbow_mm': round(z_elbow * 1000.0, 2),
                'valid': len(violations) == 0,
                'violations': violations,
                'fk_error_mm': round(err_mm, 4),
                'distance_to_current_deg': round(dist_cur, 2),
            }
        )

    # Clasificar codo_arriba vs codo_abajo comparando altura real del codo
    if len(candidates) == 2:
        if candidates[0]['z_elbow_mm'] >= candidates[1]['z_elbow_mm']:
            candidates[0]['config'] = 'codo_arriba'
            candidates[1]['config'] = 'codo_abajo'
        else:
            candidates[0]['config'] = 'codo_abajo'
            candidates[1]['config'] = 'codo_arriba'

    valid_solutions = [c for c in candidates if c['valid']]
    selected = (
        min(valid_solutions, key=lambda c: c['distance_to_current_deg'])
        if valid_solutions
        else None
    )

    reason = 'OK'
    if not valid_solutions:
        reason = 'Punto cinematicamente alcanzable, pero todas las soluciones violan limites seguros.'

    return {
        'reachable': len(valid_solutions) > 0,
        'kinematically_reachable': True,
        'reason': reason,
        'solutions': candidates,
        'valid_solutions': valid_solutions,
        'selected': selected,
    }


def interpolate_segment(
    q0: Sequence[float],
    qf: Sequence[float],
    n_steps: int,
    method: str = 'cubic',
) -> np.ndarray:
    """Interpola entre q0 y qf en n_steps pasos usando linear, cubic, quintic o hold."""
    q0_arr = np.asarray(q0, dtype=float)
    qf_arr = np.asarray(qf, dtype=float)
    n_steps = max(2, int(n_steps))
    tau = np.linspace(0.0, 1.0, n_steps)

    method_key = method.strip().lower()
    if method_key == 'hold':
        s = np.zeros_like(tau)
        s[-1] = 1.0
    elif method_key == 'linear':
        s = tau
    elif method_key == 'quintic':
        s = 10.0 * (tau ** 3) - 15.0 * (tau ** 4) + 6.0 * (tau ** 5)
    else:
        s = 3.0 * (tau ** 2) - 2.0 * (tau ** 3)

    return q0_arr[None, :] + s[:, None] * (qf_arr - q0_arr)[None, :]
