#!/usr/bin/env python3
"""Actividad 15 — Validador y Ejecutor Autonomo de Coreografia Robotica."""

from __future__ import annotations

import argparse
import math
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import JointState
import yaml

from lab05_code.kinematics import (
    JOINT_NAMES,
    LAB5_ROOT,
    check_joint_limits,
    interpolate_segment,
    load_safe_limits,
)

DEG = math.pi / 180.0


def load_choreography_yaml(path: Path) -> Dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding='utf-8')) or {}
    if not isinstance(data, dict) or 'keyframes' not in data:
        raise ValueError(f'Archivo YAML invalido (falta clave keyframes): {path}')
    return data


def _joints_dict_to_list(jdict: Dict[str, Any]) -> List[float]:
    return [float(jdict.get(name, 0.0)) for name in JOINT_NAMES]


def validate_choreography(
    data: Dict[str, Any],
    limits_deg: Optional[Dict[str, Tuple[float, float]]] = None,
) -> Dict[str, Any]:
    """Valida todos los requisitos de la Actividad 15 para una coreografia."""
    lim = limits_deg or load_safe_limits()
    keyframes = data.get('keyframes', [])
    errors: List[str] = []

    if len(keyframes) < 2:
        return {
            'valid': False,
            'duration_s': 0.0,
            'starts_at_home': False,
            'ends_at_home': False,
            'all_joints_used': False,
            'within_limits': False,
            'joint_ranges_deg': {},
            'errors': ['Se requieren al menos 2 keyframes.'],
        }

    times = [float(kf.get('t', 0.0)) for kf in keyframes]
    for i in range(1, len(times)):
        if times[i] <= times[i - 1]:
            errors.append(f'Keyframe {i} tiene t={times[i]}s <= anterior t={times[i - 1]}s.')

    duration = times[-1] - times[0]
    first_q = _joints_dict_to_list(keyframes[0].get('joints', {}))
    last_q = _joints_dict_to_list(keyframes[-1].get('joints', {}))
    starts_at_home = all(abs(v) <= 0.5 for v in first_q)
    ends_at_home = all(abs(v) <= 0.5 for v in last_q)

    if not starts_at_home:
        errors.append('El primer keyframe debe estar en posicion segura HOME (0°).')
    if not ends_at_home:
        errors.append('El ultimo keyframe debe regresar a posicion segura HOME (0°).')
    if duration < 45.0:
        errors.append(f'Duracion {duration:.1f}s es menor al minimo de 45.0s exigido.')

    limit_errors: List[str] = []
    all_q = np.array([_joints_dict_to_list(kf.get('joints', {})) for kf in keyframes], dtype=float)
    for idx, q in enumerate(all_q):
        v = check_joint_limits(q, JOINT_NAMES, lim)
        if v:
            limit_errors.append(f'Keyframe {idx} (t={times[idx]:.2f}s): ' + ', '.join(v))

    ranges: Dict[str, float] = {}
    unused: List[str] = []
    for col, name in enumerate(JOINT_NAMES):
        span = float(np.max(all_q[:, col]) - np.min(all_q[:, col]))
        ranges[name] = round(span, 2)
        if span < 5.0:
            unused.append(name)

    if unused:
        errors.append(f'Articulaciones con movimiento insuficiente (<5°): {", ".join(unused)}')
    errors.extend(limit_errors)

    return {
        'valid': len(errors) == 0,
        'duration_s': round(duration, 2),
        'keyframe_count': len(keyframes),
        'starts_at_home': starts_at_home,
        'ends_at_home': ends_at_home,
        'all_joints_used': len(unused) == 0,
        'within_limits': len(limit_errors) == 0,
        'joint_ranges_deg': ranges,
        'errors': errors,
    }


def sample_choreography(data: Dict[str, Any], rate_hz: Optional[int] = None) -> Tuple[np.ndarray, np.ndarray, List[str]]:
    """Convierte los keyframes YAML en muestras uniformes a rate_hz."""
    keyframes = sorted(data.get('keyframes', []), key=lambda k: float(k.get('t', 0.0)))
    hz = int(rate_hz or data.get('rate_hz', 30))
    t0 = float(keyframes[0]['t'])
    t_end = float(keyframes[-1]['t'])
    dt = 1.0 / max(10, hz)

    t_samples: List[float] = []
    q_samples: List[np.ndarray] = []
    sections: List[str] = []

    for i in range(len(keyframes) - 1):
        kf_a = keyframes[i]
        kf_b = keyframes[i + 1]
        ta = float(kf_a['t'])
        tb = float(kf_b['t'])
        seg_dur = max(dt, tb - ta)
        n_steps = max(2, int(round(seg_dur * hz)))
        qa = _joints_dict_to_list(kf_a.get('joints', {}))
        qb = _joints_dict_to_list(kf_b.get('joints', {}))
        interp = str(kf_b.get('interp', 'cubic'))
        seg = interpolate_segment(qa, qb, n_steps, method=interp)
        seg_t = np.linspace(ta - t0, tb - t0, n_steps, endpoint=False)
        sec_label = str(kf_b.get('section', f'Paso {i+1}'))
        for row_t, row_q in zip(seg_t, seg[:-1]):
            t_samples.append(float(row_t))
            q_samples.append(row_q)
            sections.append(sec_label)

    # Muestra final exacta en t_end
    t_samples.append(t_end - t0)
    q_samples.append(np.array(_joints_dict_to_list(keyframes[-1].get('joints', {})), dtype=float))
    sections.append(str(keyframes[-1].get('section', 'Final')))

    return np.asarray(t_samples, dtype=float), np.vstack(q_samples), sections


class DanceNode(Node):
    def __init__(self) -> None:
        super().__init__('dance_choreography')
        self.cmd_pub = self.create_publisher(JointState, '/pincher/command', 10)

    def send(self, q_deg) -> None:
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = list(JOINT_NAMES)
        msg.position = [float(v) * DEG for v in q_deg]
        self.cmd_pub.publish(msg)


def _launch_audio_player(audio_path: Optional[Path]) -> Optional[subprocess.Popen]:
    if audio_path is None or not audio_path.is_file():
        return None
    if shutil.which('ffplay'):
        return subprocess.Popen(
            ['ffplay', '-nodisp', '-autoexit', '-loglevel', 'quiet', str(audio_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    if shutil.which('paplay') and audio_path.suffix.lower() in ('.wav', '.ogg'):
        return subprocess.Popen(['paplay', str(audio_path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if shutil.which('aplay') and audio_path.suffix.lower() == '.wav':
        return subprocess.Popen(['aplay', '-q', str(audio_path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return None


def main() -> None:
    default_yaml = LAB5_ROOT / 'choreography' / 'coreografia_chipi_chipi.yaml'
    parser = argparse.ArgumentParser(description='Actividad 15 - Coreografia Robotica Phantom X100')
    parser.add_argument('--yaml', default=str(default_yaml), help='Ruta al archivo YAML de coreografia')
    parser.add_argument('--audio', default='', help='Ruta opcional al archivo MP3/WAV/OGG')
    parser.add_argument('--validate-only', action='store_true', help='Valida la coreografia y termina')
    parser.add_argument('--duration-limit', type=float, default=0.0, help='Limita duracion en pruebas (0=completa)')
    args, _ = parser.parse_known_args()

    yaml_path = Path(args.yaml)
    data = load_choreography_yaml(yaml_path)
    report = validate_choreography(data)

    print(f'=== Validacion de Coreografia: {data.get("title", yaml_path.name)} ===')
    print(f'  Duracion:        {report["duration_s"]:.2f} s (min 45.0 s)')
    print(f'  Keyframes:       {report.get("keyframe_count", 0)}')
    print(f'  Inicio/Fin HOME: {report["starts_at_home"]} / {report["ends_at_home"]}')
    print(f'  5 Articulaciones:{report["all_joints_used"]} | Rangos(deg): {report["joint_ranges_deg"]}')
    print(f'  Limites seguros: {report["within_limits"]}')
    if report['errors']:
        for err in report['errors']:
            print(f'  [ERROR] {err}')
    else:
        print('  [OK] Coreografia valida y lista para ejecucion autonoma.')

    if args.validate_only:
        if not report['valid']:
            raise SystemExit(1)
        return

    if not report['valid']:
        raise RuntimeError('La coreografia no cumple los requisitos de seguridad/Actividad 15.')

    t_samples, q_samples, sections = sample_choreography(data)
    audio_path = Path(args.audio) if args.audio else None
    if audio_path is None and data.get('audio_file'):
        candidate = LAB5_ROOT / 'choreography' / 'audio' / str(data['audio_file'])
        if candidate.is_file():
            audio_path = candidate

    rclpy.init()
    node = DanceNode()
    audio_proc = None
    try:
        node.send([0.0, 0.0, 0.0, 0.0, 0.0])
        time.sleep(0.6)
        audio_proc = _launch_audio_player(audio_path)
        t_start = time.monotonic()
        last_sec = ''

        for t_target, q_deg, sec in zip(t_samples, q_samples, sections):
            if args.duration_limit > 0.0 and t_target > args.duration_limit:
                break
            now = time.monotonic() - t_start
            wait = t_target - now
            if wait > 0:
                time.sleep(wait)
            node.send(q_deg)
            if sec != last_sec:
                print(f'  [{t_target:5.2f}s] {sec}')
                last_sec = sec

        node.send([0.0, 0.0, 0.0, 0.0, 0.0])
        time.sleep(0.5)
    except (KeyboardInterrupt, ExternalShutdownException):
        node.send([0.0, 0.0, 0.0, 0.0, 0.0])
    finally:
        if audio_proc is not None and audio_proc.poll() is None:
            audio_proc.terminate()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
