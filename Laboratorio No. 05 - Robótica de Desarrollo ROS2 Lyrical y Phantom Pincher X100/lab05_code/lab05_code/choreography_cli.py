#!/usr/bin/env python3
"""Diseñador y reproductor interactivo de coreografias por terminal (100% CLI, sin HTML)."""

from __future__ import annotations

import argparse
import math
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import yaml

from lab05_code.choreography import (
    _launch_audio_player,
    sample_choreography,
    validate_choreography,
)
from lab05_code.kinematics import (
    JOINT_NAMES,
    LAB5_ROOT,
    check_joint_limits,
    fk_dh,
    load_safe_limits,
)

DEG = math.pi / 180.0
VALID_INTERP = ('linear', 'cubic', 'quintic', 'hold')

PRESETS: Dict[str, List[float]] = {
    'home': [0.0, 0.0, 0.0, 0.0, 0.0],
    'arriba': [0.0, -15.0, -10.0, 25.0, 22.0],
    'abajo': [0.0, 28.0, 42.0, -30.0, -18.0],
    'horizontal': [0.0, -15.0, 25.0, 80.0, 0.0],
    'adelante': [0.0, 35.0, 25.0, -15.0, 18.0],
    'atras': [0.0, -25.0, -15.0, 20.0, -15.0],
    'saludo': [30.0, -10.0, 20.0, 80.0, 25.0],
    'estirado': [0.0, -10.0, 5.0, 5.0, 10.0],
}

JOINT_ALIASES: Dict[str, int] = {
    '1': 0, 'waist': 0, 'base': 0, 'q1': 0,
    '2': 1, 'shoulder': 1, 'hombro': 1, 'q2': 1,
    '3': 2, 'elbow': 2, 'codo': 2, 'q3': 2,
    '4': 3, 'wrist': 3, 'muneca': 3, 'q4': 3,
    '5': 4, 'gripper': 4, 'pinza': 4, 'q5': 4,
}


class CliPublisherNode(Node):
    """Publicador ligero en /pincher/command para previsualizacion en tiempo real."""

    def __init__(self) -> None:
        super().__init__('choreography_cli_designer')
        self.cmd_pub = self.create_publisher(JointState, '/pincher/command', 10)

    def send(self, q_deg: List[float]) -> None:
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = list(JOINT_NAMES)
        msg.position = [float(v) * DEG for v in q_deg]
        self.cmd_pub.publish(msg)


def _default_choreography(yaml_path: Path) -> Dict[str, Any]:
    return {
        'title': yaml_path.stem.replace('_', ' ').title(),
        'song': '',
        'bpm': 120.0,
        'rate_hz': 50,
        'audio_file': '',
        'keyframes': [
            {
                't': 0.0,
                'section': 'Home',
                'interp': 'quintic',
                'joints': {j: 0.0 for j in JOINT_NAMES},
            }
        ],
    }


def _load_or_init_yaml(yaml_path: Path) -> Dict[str, Any]:
    if yaml_path.is_file():
        data = yaml.safe_load(yaml_path.read_text(encoding='utf-8')) or {}
        if isinstance(data, dict) and isinstance(data.get('keyframes'), list):
            if 'title' not in data and 'name' in data:
                data['title'] = data['name']
            return data
    return _default_choreography(yaml_path)


def _resolve_audio(audio_spec: str) -> Optional[Path]:
    if not audio_spec:
        return None
    direct = Path(audio_spec).expanduser()
    if direct.is_file():
        return direct
    in_audio_dir = LAB5_ROOT / 'choreography' / 'audio' / audio_spec
    if in_audio_dir.is_file():
        return in_audio_dir
    return None


def _analyze_audio(audio_path: Path) -> None:
    """Extrae duracion, BPM aproximado y picos de energia usando ffmpeg + numpy."""
    if not shutil.which('ffmpeg'):
        print('[ERROR] ffmpeg no esta instalado (sudo apt install ffmpeg).')
        return

    sr = 8000
    proc = subprocess.run(
        [
            'ffmpeg', '-v', 'error', '-i', str(audio_path),
            '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-',
        ],
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout:
        err = proc.stderr.decode('utf-8', errors='replace').strip()
        print(f'[ERROR] No se pudo decodificar el audio: {err or "sin datos"}')
        return

    samples = np.frombuffer(proc.stdout, dtype=np.float32)
    duration_s = len(samples) / float(sr)
    hop = int(sr * 0.05)  # 50 ms ventanas
    n_frames = len(samples) // hop
    if n_frames < 4:
        print(f'Audio demasiado corto ({duration_s:.2f} s).')
        return

    trimmed = samples[: n_frames * hop].reshape(n_frames, hop)
    rms = np.sqrt(np.mean(trimmed * trimmed, axis=1))
    times = np.arange(n_frames) * (hop / float(sr))

    # Estimacion de BPM por autocorrelacion del flujo de energia (onset envelope)
    onset = np.maximum(0.0, np.diff(rms, prepend=rms[0]))
    onset_centered = onset - np.mean(onset)
    ac = np.correlate(onset_centered, onset_centered, mode='full')[len(onset_centered) - 1 :]
    fps = sr / float(hop)  # 20 Hz
    min_lag = max(1, int(round(fps * 60.0 / 180.0)))
    max_lag = min(len(ac) - 1, int(round(fps * 60.0 / 60.0)))
    bpm_est = 120.0
    if max_lag > min_lag:
        best_lag = min_lag + int(np.argmax(ac[min_lag : max_lag + 1]))
        bpm_est = 60.0 * fps / float(best_lag)

    # Picos de ataque locales separados al menos 1.0 s
    thresh = float(np.mean(onset) + 1.2 * np.std(onset))
    peaks: List[float] = []
    last_t = -10.0
    for idx in range(1, len(onset) - 1):
        if onset[idx] > thresh and onset[idx] >= onset[idx - 1] and onset[idx] >= onset[idx + 1]:
            t_cur = float(times[idx])
            if t_cur - last_t >= 1.0:
                peaks.append(t_cur)
                last_t = t_cur

    print(f'=== Analisis de Audio: {audio_path.name} ===')
    print(f'  Duracion:      {duration_s:.2f} s')
    print(f'  BPM estimado:  {bpm_est:.1f} BPM')
    print(f'  Picos (<=20):  {", ".join(f"{t:.2f}s" for t in peaks[:20]) or "ninguno"}')
    print('  Resumen RMS por tramos de 5 s:')
    step = max(1, int(round(5.0 * fps)))
    max_rms = max(float(np.max(rms)), 1e-6)
    for start in range(0, len(rms), step):
        seg_t = float(times[start])
        seg_level = float(np.mean(rms[start : start + step])) / max_rms
        bars = '#' * max(1, int(round(seg_level * 20)))
        print(f'    {seg_t:5.1f}s | {bars:<20} ({seg_level * 100:4.0f}%)')


def _print_help() -> None:
    print(
        """Comandos disponibles:
  help                                    Muestra esta ayuda
  move <q1> <q2> <q3> <q4> <q5>           Mueve las 5 juntas (deg) y previsualiza en RViz2
  joint <nombre|1..5> <deg>               Ajusta una articulacion (waist..gripper)
  preset [nombre]                         Aplica o lista poses rapidas (home, horizontal, ...)
  add <t_s> [interp] [seccion]            Guarda la pose actual en t_s (interp: linear|cubic|quintic|hold)
  list                                    Lista todos los keyframes actuales
  goto <idx>                              Carga el keyframe <idx> y lo muestra en RViz2
  del <idx>                               Elimina el keyframe <idx>
  meta <title|song|bpm|rate_hz|audio_file> <valor>
                                          Actualiza metadatos de la coreografia
  close_home <t_s>                        Agrega keyframe final en HOME (0,0,0,0,0)
  validate                                Valida requisitos de Actividad 15 y limites seguros
  save [ruta.yaml]                        Guarda el archivo YAML
  play [duracion_max_s]                   Reproduce en RViz2 / robot real (+ audio si existe)
  analyze <ruta_audio>                    Calcula duracion, BPM y picos con ffmpeg
  quit | exit                             Sale del disenador"""
    )


def _format_joints(q_deg: List[float]) -> str:
    return '[' + ', '.join(f'{v:+.1f}' for v in q_deg) + ']'


def _publish_and_report(
    q_deg: List[float],
    limits: Dict[str, Any],
    node: Optional[CliPublisherNode],
) -> None:
    violations = check_joint_limits(q_deg, JOINT_NAMES, limits)
    if violations:
        print(f'[AVISO LIMITES] {"; ".join(violations)}')
    if node is not None:
        node.send(q_deg)
    fk = fk_dh(q_deg)
    print(
        f'Pose deg={_format_joints(q_deg)} | '
        f'TCP=({fk["x_mm"]:+.1f}, {fk["y_mm"]:+.1f}, {fk["z_mm"]:+.1f}) mm | '
        f'pitch_horiz={fk["pitch_horiz_deg"]:+.1f}°'
    )


def main() -> None:
    default_yaml = LAB5_ROOT / 'choreography' / 'mi_coreografia.yaml'
    parser = argparse.ArgumentParser(
        description='Disenador interactivo de coreografias Phantom X100 (100% CLI, sin HTML).'
    )
    parser.add_argument('--yaml', default=str(default_yaml), help='Ruta al YAML de coreografia')
    parser.add_argument('--no-ros', action='store_true', help='Modo offline sin publicar en /pincher/command')
    args, _ = parser.parse_known_args()

    yaml_path = Path(args.yaml).expanduser()
    data = _load_or_init_yaml(yaml_path)
    limits = load_safe_limits()
    current_q: List[float] = [0.0, 0.0, 0.0, 0.0, 0.0]
    if data.get('keyframes'):
        first_joints = data['keyframes'][0].get('joints', {})
        current_q = [float(first_joints.get(j, 0.0)) for j in JOINT_NAMES]

    node: Optional[CliPublisherNode] = None
    if not args.no_ros:
        rclpy.init()
        node = CliPublisherNode()

    interactive = sys.stdin.isatty()
    print(f'=== Lab 05 Choreography CLI (archivo: {yaml_path}) ===')
    print(f'Keyframes cargados: {len(data.get("keyframes", []))} | Escribe "help" para ver comandos.')

    try:
        while True:
            try:
                line = input('choreo> ') if interactive else sys.stdin.readline()
                if not interactive and line == '':
                    break
            except (EOFError, KeyboardInterrupt):
                print()
                break

            line = line.strip()
            if not line or line.startswith('#'):
                continue

            try:
                parts = shlex.split(line)
            except ValueError as exc:
                print(f'[ERROR] Sintaxis invalida: {exc}')
                continue

            cmd = parts[0].lower()
            rest = parts[1:]

            if cmd in ('quit', 'exit', 'q'):
                break
            elif cmd == 'help':
                _print_help()
            elif cmd == 'move':
                if len(rest) != 5:
                    print('Uso: move <q1> <q2> <q3> <q4> <q5>')
                    continue
                try:
                    current_q = [float(v) for v in rest]
                except ValueError:
                    print('[ERROR] Todos los angulos deben ser numericos.')
                    continue
                _publish_and_report(current_q, limits, node)
            elif cmd == 'joint':
                if len(rest) != 2 or rest[0].lower() not in JOINT_ALIASES:
                    print('Uso: joint <waist|shoulder|elbow|wrist|gripper|1..5> <deg>')
                    continue
                idx = JOINT_ALIASES[rest[0].lower()]
                try:
                    current_q[idx] = float(rest[1])
                except ValueError:
                    print('[ERROR] El angulo debe ser numerico.')
                    continue
                _publish_and_report(current_q, limits, node)
            elif cmd == 'preset':
                if not rest:
                    for pname, pvals in PRESETS.items():
                        print(f'  {pname:<12}: {_format_joints(pvals)}')
                    continue
                pname = rest[0].lower()
                if pname not in PRESETS:
                    print(f'[ERROR] Preset desconocido "{pname}". Opciones: {", ".join(PRESETS)}')
                    continue
                current_q = list(PRESETS[pname])
                _publish_and_report(current_q, limits, node)
            elif cmd == 'add':
                if not rest:
                    print('Uso: add <t_s> [interp=quintic] [seccion=Seccion]')
                    continue
                try:
                    t_sec = round(float(rest[0]), 3)
                except ValueError:
                    print('[ERROR] t_s debe ser un numero en segundos.')
                    continue
                interp = 'quintic'
                sec_start = 1
                if len(rest) >= 2 and rest[1].lower() in VALID_INTERP:
                    interp = rest[1].lower()
                    sec_start = 2
                section = ' '.join(rest[sec_start:]).strip() or f'Pose t={t_sec:.2f}s'
                entry = {
                    't': t_sec,
                    'section': section,
                    'interp': interp,
                    'joints': {j: round(current_q[i], 2) for i, j in enumerate(JOINT_NAMES)},
                }
                kfs = [kf for kf in data.get('keyframes', []) if abs(float(kf.get('t', -1.0)) - t_sec) > 1e-4]
                kfs.append(entry)
                kfs.sort(key=lambda kf: float(kf.get('t', 0.0)))
                data['keyframes'] = kfs
                print(f'[OK] Keyframe guardado en t={t_sec:.2f}s ({interp}) | {section} | Total={len(kfs)}')
            elif cmd == 'list':
                kfs = data.get('keyframes', [])
                if not kfs:
                    print('(Sin keyframes)')
                    continue
                print('idx |    t (s) | interp  | waist  shld  elbow wrist grip  | seccion')
                print('-' * 78)
                for idx, kf in enumerate(kfs):
                    jd = kf.get('joints', {})
                    vals = [float(jd.get(j, 0.0)) for j in JOINT_NAMES]
                    print(
                        f'{idx:3d} | {float(kf.get("t", 0.0)):8.2f} | '
                        f'{str(kf.get("interp", "quintic")):<7} | '
                        f'{vals[0]:+5.1f} {vals[1]:+5.1f} {vals[2]:+5.1f} {vals[3]:+5.1f} {vals[4]:+5.1f} | '
                        f'{kf.get("section", "")}'
                    )
            elif cmd == 'goto':
                if len(rest) != 1:
                    print('Uso: goto <idx>')
                    continue
                kfs = data.get('keyframes', [])
                try:
                    idx = int(rest[0])
                    kf = kfs[idx]
                except (ValueError, IndexError):
                    print('[ERROR] Indice de keyframe invalido.')
                    continue
                jd = kf.get('joints', {})
                current_q = [float(jd.get(j, 0.0)) for j in JOINT_NAMES]
                print(f'Cargado idx={idx} (t={float(kf.get("t", 0.0)):.2f}s - {kf.get("section", "")})')
                _publish_and_report(current_q, limits, node)
            elif cmd == 'del':
                if len(rest) != 1:
                    print('Uso: del <idx>')
                    continue
                kfs = data.get('keyframes', [])
                try:
                    idx = int(rest[0])
                    removed = kfs.pop(idx)
                except (ValueError, IndexError):
                    print('[ERROR] Indice invalido.')
                    continue
                print(f'[OK] Eliminado idx={idx} (t={float(removed.get("t", 0.0)):.2f}s).')
            elif cmd == 'meta':
                if len(rest) < 2:
                    print('Uso: meta <title|song|bpm|rate_hz|audio_file> <valor>')
                    continue
                key = rest[0].lower()
                val_raw = ' '.join(rest[1:])
                if key not in ('title', 'name', 'song', 'bpm', 'rate_hz', 'audio_file'):
                    print('[ERROR] Campo no reconocido.')
                    continue
                if key == 'name':
                    key = 'title'
                try:
                    if key == 'bpm':
                        data[key] = float(val_raw)
                    elif key == 'rate_hz':
                        data[key] = int(val_raw)
                    else:
                        data[key] = val_raw
                except ValueError:
                    print('[ERROR] Valor numerico invalido para bpm/rate_hz.')
                    continue
                print(f'[OK] {key} = {data[key]}')
            elif cmd == 'close_home':
                if len(rest) != 1:
                    print('Uso: close_home <t_s>')
                    continue
                try:
                    t_sec = round(float(rest[0]), 3)
                except ValueError:
                    print('[ERROR] t_s debe ser numerico.')
                    continue
                current_q = [0.0, 0.0, 0.0, 0.0, 0.0]
                kfs = [kf for kf in data.get('keyframes', []) if abs(float(kf.get('t', -1.0)) - t_sec) > 1e-4]
                kfs.append({
                    't': t_sec,
                    'section': 'Regreso seguro HOME',
                    'interp': 'quintic',
                    'joints': {j: 0.0 for j in JOINT_NAMES},
                })
                kfs.sort(key=lambda kf: float(kf.get('t', 0.0)))
                data['keyframes'] = kfs
                _publish_and_report(current_q, limits, node)
            elif cmd == 'validate':
                report = validate_choreography(data, limits)
                print(f'Valida: {report["valid"]} | Duracion: {report["duration_s"]:.2f} s | Keyframes: {report.get("keyframe_count", 0)}')
                print(f'HOME inicio/fin: {report["starts_at_home"]}/{report["ends_at_home"]} | 5 juntas usadas: {report["all_joints_used"]} | Limites: {report["within_limits"]}')
                print(f'Rangos (deg): {report["joint_ranges_deg"]}')
                for err in report['errors']:
                    print(f'  [ERROR] {err}')
            elif cmd == 'save':
                target = Path(rest[0]).expanduser() if rest else yaml_path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding='utf-8')
                yaml_path = target
                print(f'[OK] Guardado en {yaml_path}')
            elif cmd == 'play':
                report = validate_choreography(data, limits)
                if not report['within_limits']:
                    print('[ERROR] Hay articulaciones fuera de limites seguros; corrige antes de reproducir.')
                    continue
                if len(data.get('keyframes', [])) < 2:
                    print('[ERROR] Se necesitan al menos 2 keyframes para reproducir.')
                    continue
                dur_lim = 0.0
                if rest:
                    try:
                        dur_lim = float(rest[0])
                    except ValueError:
                        print('[ERROR] duracion_max_s debe ser numerico.')
                        continue
                if node is None:
                    print('[AVISO] Ejecutando en modo --no-ros: no se enviaran comandos a /pincher/command.')
                t_samples, q_samples, sections = sample_choreography(data)
                audio_path = _resolve_audio(str(data.get('audio_file', '')))
                audio_proc = _launch_audio_player(audio_path)
                last_sec = ''
                try:
                    if node is not None:
                        node.send([0.0, 0.0, 0.0, 0.0, 0.0])
                        time.sleep(0.4)
                    t0 = time.monotonic()
                    for t_target, q_deg, sec in zip(t_samples, q_samples, sections):
                        if dur_lim > 0.0 and t_target > dur_lim:
                            break
                        wait = t_target - (time.monotonic() - t0)
                        if wait > 0:
                            time.sleep(wait)
                        if node is not None:
                            node.send(list(q_deg))
                        if sec != last_sec:
                            print(f'  [{t_target:5.2f}s] {sec}')
                            last_sec = sec
                    current_q = list(q_samples[-1])
                except KeyboardInterrupt:
                    print('\n[INFO] Reproduccion detenida por usuario (Ctrl+C).')
                finally:
                    if audio_proc is not None and audio_proc.poll() is None:
                        audio_proc.terminate()
            elif cmd == 'analyze':
                if not rest:
                    print('Uso: analyze <ruta_audio>')
                    continue
                target_audio = _resolve_audio(' '.join(rest))
                if target_audio is None:
                    print(f'[ERROR] Archivo de audio no encontrado: {" ".join(rest)}')
                    continue
                _analyze_audio(target_audio)
            else:
                print(f'[ERROR] Comando desconocido "{cmd}". Escribe "help".')
    finally:
        if node is not None:
            node.destroy_node()
            if rclpy.ok():
                rclpy.shutdown()


if __name__ == '__main__':
    main()
