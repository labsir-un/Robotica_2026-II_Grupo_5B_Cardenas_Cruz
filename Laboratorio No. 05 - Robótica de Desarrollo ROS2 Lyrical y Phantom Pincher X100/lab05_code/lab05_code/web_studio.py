#!/usr/bin/env python3
"""Servidor Web HMI y Estudio Disenador de Coreografia para Lab 05 (ROS 2 Lyrical Luth)."""

from __future__ import annotations

import argparse
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import os
from pathlib import Path
import queue
import re
import threading
import time
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, unquote, urlparse

import numpy as np
import rclpy
from geometry_msgs.msg import Point
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import JointState
from std_msgs.msg import String, UInt32
from std_srvs.srv import SetBool, Trigger
from visualization_msgs.msg import Marker
import yaml

from lab05_code.choreography import sample_choreography, validate_choreography
from lab05_code.kinematics import (
    ACT7_CONFIGS,
    DEFAULT_SAFE_LIMITS_DEG,
    DH_TABLE,
    JOINT_LABELS,
    JOINT_NAMES,
    KIT_Z_OFFSET,
    LAB5_ROOT,
    URDF_LIMITS_DEG,
    check_joint_limits,
    fk_dh,
    ik_solve,
    interpolate_segment,
    load_safe_limits,
    save_safe_limits,
)
from lab05_code.studio_ui import STUDIO_HTML
from lab05_code.tracing import generate_shape_points

DEG = math.pi / 180.0
POSES_FILE: Path = LAB5_ROOT / 'poses' / 'teach_repeat_poses.yaml'
CHOREO_DIR: Path = LAB5_ROOT / 'choreography'
AUDIO_DIR: Path = CHOREO_DIR / 'audio'


def _safe_filename(name: str, allowed_exts: tuple[str, ...]) -> str:
    base = Path(name).name.strip()
    base = re.sub(r'[^A-Za-z0-9._-]+', '_', base)
    if not base:
        base = 'archivo'
    if not any(base.lower().endswith(ext) for ext in allowed_exts):
        base += allowed_exts[0]
    return base


class WebStudioNode(Node):
    """Nodo central ROS 2 que conecta el HMI web con /pincher/command y RViz2."""

    def __init__(self) -> None:
        super().__init__('lab05_web_studio')
        self.declare_parameter('port', 5050)
        self.port = int(self.get_parameter('port').value)

        self.cmd_pub = self.create_publisher(JointState, '/pincher/command', 10)
        self.speed_pub = self.create_publisher(UInt32, '/pincher/profile_velocity', 10)
        marker_qos = QoSProfile(
            depth=5,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
        )
        self.marker_pub = self.create_publisher(Marker, '/tcp_trajectory', marker_qos)

        self.state_lock = threading.Lock()
        self.current_rad: Dict[str, float] = {j: 0.0 for j in JOINT_NAMES}
        self.status_text: str = 'Conectado a ROS 2 Lyrical Luth'

        self.create_subscription(JointState, '/joint_states', self._joint_cb, 10)
        self.create_subscription(String, '/pincher/status', self._status_cb, 10)

        self.home_cli = self.create_client(Trigger, '/pincher/home')
        self.stop_cli = self.create_client(Trigger, '/pincher/software_stop')
        self.torque_cli = self.create_client(SetBool, '/pincher/torque_enable')

        self.command_queue: queue.Queue = queue.Queue()
        self.task_lock = threading.Lock()
        self.task_stop = threading.Event()
        self.task_info: Dict[str, Any] = {'running': False, 'mode': 'idle', 'progress': 0, 'detail': 'Listo'}

        self.poses_lock = threading.Lock()
        self.poses: List[Dict[str, Any]] = self._load_poses()

    def _joint_cb(self, msg: JointState) -> None:
        with self.state_lock:
            for name, pos in zip(msg.name, msg.position):
                if name in self.current_rad:
                    self.current_rad[name] = float(pos)

    def _status_cb(self, msg: String) -> None:
        with self.state_lock:
            self.status_text = msg.data

    def get_current_deg_list(self) -> List[float]:
        with self.state_lock:
            return [self.current_rad[j] / DEG for j in JOINT_NAMES]

    def _load_poses(self) -> List[Dict[str, Any]]:
        if not POSES_FILE.is_file():
            return []
        try:
            data = yaml.safe_load(POSES_FILE.read_text(encoding='utf-8'))
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def _save_poses(self) -> None:
        POSES_FILE.parent.mkdir(parents=True, exist_ok=True)
        POSES_FILE.write_text(
            yaml.safe_dump(self.poses, sort_keys=False, allow_unicode=True),
            encoding='utf-8',
        )

    def enqueue_move(self, names: List[str], positions_rad: List[float]) -> None:
        self.command_queue.put({'type': 'move', 'name': names, 'position': positions_rad})

    def enqueue_speed(self, speed: int) -> None:
        self.command_queue.put({'type': 'speed', 'speed': int(speed)})

    def enqueue_service(self, srv: str, flag: bool = True) -> None:
        self.command_queue.put({'type': 'service', 'srv': srv, 'flag': flag})

    def enqueue_marker(self, pts: List[List[float]]) -> None:
        self.command_queue.put({'type': 'marker', 'points': pts})

    def process_queue(self) -> None:
        for _ in range(20):
            try:
                cmd = self.command_queue.get_nowait()
            except queue.Empty:
                break
            ctype = cmd['type']
            if ctype == 'move':
                msg = JointState()
                msg.header.stamp = self.get_clock().now().to_msg()
                msg.name = list(cmd['name'])
                msg.position = [float(p) for p in cmd['position']]
                self.cmd_pub.publish(msg)
            elif ctype == 'speed':
                msg = UInt32()
                msg.data = max(0, min(1023, int(cmd['speed'])))
                self.speed_pub.publish(msg)
            elif ctype == 'service':
                srv = cmd['srv']
                if srv == 'home':
                    if self.home_cli.service_is_ready():
                        self.home_cli.call_async(Trigger.Request())
                    self.enqueue_move(list(JOINT_NAMES), [0.0] * 5)
                elif srv == 'stop' and self.stop_cli.service_is_ready():
                    self.stop_cli.call_async(Trigger.Request())
                elif srv == 'torque' and self.torque_cli.service_is_ready():
                    req = SetBool.Request()
                    req.data = bool(cmd.get('flag', True))
                    self.torque_cli.call_async(req)
            elif ctype == 'marker':
                self._publish_marker(cmd['points'])

    def _publish_marker(self, points: List[List[float]]) -> None:
        marker = Marker()
        marker.header.frame_id = 'base_link'
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = 'tcp_traj'
        marker.id = 0
        if not points:
            marker.action = Marker.DELETEALL
            self.marker_pub.publish(marker)
            return
        marker.type = Marker.LINE_STRIP
        marker.action = Marker.ADD
        marker.pose.orientation.w = 1.0
        marker.scale.x = 0.005
        marker.color.r = 0.1
        marker.color.g = 0.75
        marker.color.b = 0.95
        marker.color.a = 1.0
        for p in points:
            marker.points.append(Point(x=float(p[0]), y=float(p[1]), z=float(p[2])))
        self.marker_pub.publish(marker)

    def stop_active_task(self) -> None:
        self.task_stop.set()

    def start_background_task(self, mode: str, target_fn, *args) -> bool:
        with self.task_lock:
            if self.task_info['running']:
                return False
            self.task_stop.clear()
            self.task_info = {'running': True, 'mode': mode, 'progress': 0, 'detail': f'Iniciando {mode}...'}

        def _wrapper():
            try:
                target_fn(*args)
            except Exception as exc:  # noqa: BLE001
                self.get_logger().warning(f'Error en tarea {mode}: {exc}')
            finally:
                with self.task_lock:
                    self.task_info = {'running': False, 'mode': 'idle', 'progress': 100, 'detail': 'Listo'}

        threading.Thread(target=_wrapper, daemon=True).start()
        return True

    def update_task_status(self, progress: int, detail: str) -> None:
        with self.task_lock:
            self.task_info['progress'] = progress
            self.task_info['detail'] = detail

    def run_smooth_move(self, target_deg: List[float], duration: float = 1.2) -> None:
        cur = self.get_current_deg_list()
        n = max(10, int(duration * 35.0))
        traj = interpolate_segment(cur, target_deg, n, method='cubic')
        dt = duration / n
        for idx, row in enumerate(traj):
            if self.task_stop.is_set():
                return
            self.enqueue_move(list(JOINT_NAMES), [float(v) * DEG for v in row])
            self.update_task_status(int(100 * (idx + 1) / n), 'Movimiento suave interpolado')
            time.sleep(dt)

    def run_sequential(self, target_deg: List[float], delay: float = 0.8) -> None:
        for idx, (jname, val_deg) in enumerate(zip(JOINT_NAMES, target_deg)):
            if self.task_stop.is_set():
                return
            self.update_task_status(int(100 * (idx + 1) / 5), f'Moviendo {JOINT_LABELS[jname]} ({idx + 1}/5)')
            self.enqueue_move([jname], [float(val_deg) * DEG])
            deadline = time.monotonic() + delay
            while time.monotonic() < deadline:
                if self.task_stop.is_set():
                    return
                time.sleep(0.05)

    def run_interpolation(self, q_start: List[float], q_end: List[float], duration: float, method: str) -> None:
        self.run_smooth_move(q_start, duration=0.8)
        if self.task_stop.is_set():
            return
        time.sleep(0.2)
        n = max(15, int(duration * 40.0))
        traj = interpolate_segment(q_start, q_end, n, method=method)
        dt = duration / n
        for idx, row in enumerate(traj):
            if self.task_stop.is_set():
                return
            self.enqueue_move(list(JOINT_NAMES), [float(v) * DEG for v in row])
            self.update_task_status(int(100 * (idx + 1) / n), f'Interpolacion {method} ({idx + 1}/{n})')
            time.sleep(dt)

    def run_sinusoidal(self, joint: str, q0: float, amp: float, freq: float, periods: int) -> None:
        limits = load_safe_limits()
        lo, hi = limits[joint]
        dur = periods / max(0.05, freq)
        n = max(20, int(dur * 40.0))
        dt = dur / n
        t_start = time.monotonic()
        for i in range(n):
            if self.task_stop.is_set():
                return
            t_cur = i * dt
            q_val = max(lo, min(hi, q0 + amp * math.sin(2.0 * math.pi * freq * t_cur)))
            self.enqueue_move([joint], [q_val * DEG])
            self.update_task_status(int(100 * (i + 1) / n), f'Sinusoidal {joint}: A={amp}° f={freq}Hz')
            sleep_for = (t_start + (i + 1) * dt) - time.monotonic()
            if sleep_for > 0:
                time.sleep(sleep_for)
        self.enqueue_move([joint], [q0 * DEG])

    def run_poses_playback(self, transition_time: float) -> None:
        with self.poses_lock:
            local_poses = list(self.poses)
        total = len(local_poses)
        for idx, pose in enumerate(local_poses):
            if self.task_stop.is_set():
                return
            pname = pose.get('name', f'Pose {idx + 1}')
            pdict = pose.get('positions', {})
            target = [float(pdict.get(j, 0.0)) for j in JOINT_NAMES]
            self.update_task_status(int(100 * idx / max(1, total)), f'Pose {idx + 1}/{total}: {pname}')
            self.run_smooth_move(target, duration=max(0.4, transition_time * 0.7))
            deadline = time.monotonic() + transition_time * 0.3
            while time.monotonic() < deadline:
                if self.task_stop.is_set():
                    return
                time.sleep(0.05)

    def run_tracing(self, joint_seq: List[List[float]], marker_pts: List[List[float]]) -> None:
        if not joint_seq:
            return
        self.enqueue_marker(marker_pts)
        self.run_smooth_move(joint_seq[0], duration=1.0)
        total = len(joint_seq)
        for idx, q_deg in enumerate(joint_seq):
            if self.task_stop.is_set():
                return
            self.enqueue_move(list(JOINT_NAMES), [float(v) * DEG for v in q_deg])
            self.update_task_status(int(100 * (idx + 1) / total), f'Trazando punto {idx + 1}/{total}')
            time.sleep(0.035)
        time.sleep(0.4)
        self.run_smooth_move([0.0, 0.0, 0.0, 0.0, 0.0], duration=1.0)

    def run_choreography(self, data: Dict[str, Any], start_time: float = 0.0, speed: float = 1.0) -> None:
        t_samples, q_samples, sections = sample_choreography(data)
        speed = max(0.25, min(2.0, float(speed)))
        # Mover suavemente al estado inicial correspondiente a start_time
        idx0 = int(np.searchsorted(t_samples, start_time))
        idx0 = min(idx0, len(q_samples) - 1)
        self.run_smooth_move(q_samples[idx0].tolist(), duration=0.6)
        if self.task_stop.is_set():
            return

        t_real0 = time.monotonic()
        total_dur = max(0.1, float(t_samples[-1] - start_time))
        for i in range(idx0, len(t_samples)):
            if self.task_stop.is_set():
                return
            rel_t = (float(t_samples[i]) - start_time) / speed
            wait = rel_t - (time.monotonic() - t_real0)
            if wait > 0:
                time.sleep(min(wait, 0.05))
                while not self.task_stop.is_set():
                    rem = rel_t - (time.monotonic() - t_real0)
                    if rem <= 0:
                        break
                    time.sleep(min(rem, 0.05))
            if self.task_stop.is_set():
                return
            self.enqueue_move(list(JOINT_NAMES), [float(v) * DEG for v in q_samples[i]])
            pct = min(100, int(100 * (float(t_samples[i]) - start_time) / total_dur))
            self.update_task_status(pct, f'[{t_samples[i]:.1f}s] {sections[i]}')


class StudioHTTPHandler(BaseHTTPRequestHandler):
    node_ref: WebStudioNode

    def __init__(self, node_ref: WebStudioNode, *args, **kwargs) -> None:
        self.node_ref = node_ref
        super().__init__(*args, **kwargs)

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return

    def _send_json(self, payload: Any, code: int = 200) -> None:
        raw = json.dumps(payload).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-Filename')
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> Dict[str, Any]:
        length = int(self.headers.get('Content-Length', 0))
        if length <= 0:
            return {}
        return json.loads(self.rfile.read(length).decode('utf-8'))

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-Filename')
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        if path in ('/', '/index.html'):
            raw = STUDIO_HTML.encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
            self.send_header('Content-Length', str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        if path == '/api/state':
            q_deg = self.node_ref.get_current_deg_list()
            fk_arm = fk_dh(q_deg, include_kit_offset=False)
            fk_kit = fk_dh(q_deg, include_kit_offset=True)
            with self.node_ref.state_lock:
                rad_map = dict(self.node_ref.current_rad)
                status_txt = self.node_ref.status_text
            with self.node_ref.task_lock:
                task = dict(self.node_ref.task_info)
            limits = load_safe_limits()
            self._send_json({
                'joints_rad': rad_map,
                'joints_deg': {j: round(v, 2) for j, v in zip(JOINT_NAMES, q_deg)},
                'fk_arm': {k: round(fk_arm[k], 2) for k in ('x_mm', 'y_mm', 'z_mm', 'roll', 'pitch', 'yaw', 'pitch_horiz_deg')},
                'fk_kit': {k: round(fk_kit[k], 2) for k in ('x_mm', 'y_mm', 'z_mm')},
                'safe_limits': {j: list(limits[j]) for j in JOINT_NAMES},
                'urdf_limits': {j: list(URDF_LIMITS_DEG[j]) for j in JOINT_NAMES},
                'act7_configs': ACT7_CONFIGS,
                'dh_table': [
                    {'joint': r['joint'], 'name': r['name'], 'theta': r['theta'], 'd_mm': round(r['d'] * 1000, 1), 'a_mm': round(r['a'] * 1000, 1), 'alpha_deg': round(math.degrees(r['alpha']), 1)}
                    for r in DH_TABLE
                ],
                'status_text': status_txt,
                'task': task,
            })
            return

        if path == '/api/limits':
            limits = load_safe_limits()
            self._send_json({
                'safe_limits': {j: list(limits[j]) for j in JOINT_NAMES},
                'urdf_limits': {j: list(URDF_LIMITS_DEG[j]) for j in JOINT_NAMES},
                'default_safe_limits': {j: list(DEFAULT_SAFE_LIMITS_DEG[j]) for j in JOINT_NAMES},
            })
            return

        if path == '/api/poses':
            with self.node_ref.poses_lock:
                self._send_json({'poses': self.node_ref.poses})
            return

        if path == '/api/choreographies':
            CHOREO_DIR.mkdir(parents=True, exist_ok=True)
            AUDIO_DIR.mkdir(parents=True, exist_ok=True)
            yamls = sorted(p.name for p in CHOREO_DIR.glob('*.yaml'))
            audios = sorted(
                p.name for p in AUDIO_DIR.iterdir()
                if p.is_file() and p.suffix.lower() in ('.mp3', '.wav', '.ogg', '.m4a')
            )
            self._send_json({'choreographies': yamls, 'audios': audios})
            return

        if path.startswith('/api/choreography/audio/'):
            fname = _safe_filename(path.split('/api/choreography/audio/', 1)[1], ('.mp3', '.wav', '.ogg', '.m4a'))
            fpath = AUDIO_DIR / fname
            if not fpath.is_file():
                self._send_json({'error': 'Audio no encontrado'}, 404)
                return
            ext = fpath.suffix.lower()
            ctype = {'mp3': 'audio/mpeg', 'wav': 'audio/wav', 'ogg': 'audio/ogg', 'm4a': 'audio/mp4'}.get(ext.lstrip('.'), 'application/octet-stream')
            total_size = fpath.stat().st_size
            range_hdr = self.headers.get('Range')
            if range_hdr and range_hdr.startswith('bytes='):
                part = range_hdr.replace('bytes=', '').split(',')[0]
                s_str, e_str = part.split('-', 1)
                start = int(s_str) if s_str else 0
                end = int(e_str) if e_str else total_size - 1
                end = min(end, total_size - 1)
                length = max(0, end - start + 1)
                self.send_response(206)
                self.send_header('Content-Type', ctype)
                self.send_header('Accept-Ranges', 'bytes')
                self.send_header('Content-Range', f'bytes {start}-{end}/{total_size}')
                self.send_header('Content-Length', str(length))
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                with open(fpath, 'rb') as f:
                    f.seek(start)
                    self.wfile.write(f.read(length))
            else:
                self.send_response(200)
                self.send_header('Content-Type', ctype)
                self.send_header('Accept-Ranges', 'bytes')
                self.send_header('Content-Length', str(total_size))
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                with open(fpath, 'rb') as f:
                    self.wfile.write(f.read())
            return

        if path.startswith('/api/choreography/'):
            fname = _safe_filename(path.split('/api/choreography/', 1)[1], ('.yaml', '.yml'))
            fpath = CHOREO_DIR / fname
            if not fpath.is_file():
                self._send_json({'error': 'Coreografia no encontrada'}, 404)
                return
            data = yaml.safe_load(fpath.read_text(encoding='utf-8')) or {}
            report = validate_choreography(data)
            self._send_json({'filename': fname, 'data': data, 'validation': report})
            return

        self._send_json({'error': 'Ruta no encontrada'}, 404)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        if path == '/api/choreography/upload_audio':
            qs = parse_qs(parsed.query)
            raw_name = self.headers.get('X-Filename') or (qs.get('filename', ['audio.mp3'])[0])
            fname = _safe_filename(raw_name, ('.mp3', '.wav', '.ogg', '.m4a'))
            length = int(self.headers.get('Content-Length', 0))
            if length <= 0 or length > 80 * 1024 * 1024:
                self._send_json({'status': 'error', 'msg': 'Tamano de archivo invalido'}, 400)
                return
            AUDIO_DIR.mkdir(parents=True, exist_ok=True)
            dst = AUDIO_DIR / fname
            dst.write_bytes(self.rfile.read(length))
            self._send_json({'status': 'ok', 'filename': fname})
            return

        try:
            body = self._read_json()
        except Exception as exc:
            self._send_json({'status': 'error', 'msg': f'JSON invalido: {exc}'}, 400)
            return

        if path == '/api/command':
            names = body.get('name', [])
            positions_rad = body.get('position')
            positions_deg = body.get('position_deg')
            if positions_deg is not None:
                positions_rad = [float(d) * DEG for d in positions_deg]
            if not names or positions_rad is None or len(names) != len(positions_rad):
                self._send_json({'status': 'error', 'msg': 'name/position invalidos'}, 400)
                return
            deg_vals = [float(p) / DEG for p in positions_rad]
            violations = check_joint_limits(deg_vals, names)
            if violations:
                self._send_json({'status': 'error', 'msg': '; '.join(violations)}, 400)
                return

            if body.get('smooth') and len(names) == 5:
                ordered = [deg_vals[names.index(j)] if j in names else 0.0 for j in JOINT_NAMES]
                if not self.node_ref.start_background_task('smooth_move', self.node_ref.run_smooth_move, ordered, float(body.get('duration', 1.2))):
                    self._send_json({'status': 'error', 'msg': 'Hay otra tarea en ejecucion; detenla primero.'}, 409)
                    return
            else:
                self.node_ref.enqueue_move(names, positions_rad)
            self._send_json({'status': 'ok'})
            return

        if path == '/api/home':
            self.node_ref.stop_active_task()
            self.node_ref.enqueue_service('home')
            self._send_json({'status': 'ok'})
            return

        if path == '/api/torque':
            self.node_ref.enqueue_service('torque', bool(body.get('enabled', True)))
            self._send_json({'status': 'ok'})
            return

        if path == '/api/emergency_stop':
            self.node_ref.stop_active_task()
            self.node_ref.enqueue_service('stop')
            self._send_json({'status': 'ok'})
            return

        if path == '/api/speed':
            self.node_ref.enqueue_speed(int(body.get('speed', 100)))
            self._send_json({'status': 'ok'})
            return

        if path == '/api/stop':
            self.node_ref.stop_active_task()
            self._send_json({'status': 'ok'})
            return

        if path == '/api/limits':
            raw_lim = body.get('safe_limits', {})
            parsed_lim = {}
            for j in JOINT_NAMES:
                vals = raw_lim.get(j, DEFAULT_SAFE_LIMITS_DEG[j])
                parsed_lim[j] = (float(vals[0]), float(vals[1]))
            saved = save_safe_limits(parsed_lim)
            self._send_json({'status': 'ok', 'safe_limits': {j: list(saved[j]) for j in JOINT_NAMES}})
            return

        if path == '/api/fk':
            q_deg = [float(v) for v in body.get('q_deg', [0, 0, 0, 0])]
            res = fk_dh(q_deg, include_kit_offset=bool(body.get('kit_offset', False)))
            self._send_json({
                'status': 'ok',
                'result': {k: round(res[k], 3) for k in ('x_mm', 'y_mm', 'z_mm', 'roll', 'pitch', 'yaw', 'pitch_horiz_deg')},
            })
            return

        if path == '/api/ik':
            x = float(body.get('x_mm', 150.0)) / 1000.0
            y = float(body.get('y_mm', 0.0)) / 1000.0
            z = float(body.get('z_mm', 120.0)) / 1000.0
            theta = float(body.get('theta_deg', 0.0))
            kit = bool(body.get('kit_offset', False))
            res = ik_solve(x, y, z, theta_deg=theta, current_q_deg=self.node_ref.get_current_deg_list(), include_kit_offset=kit)
            self._send_json({'status': 'ok', 'ik': res})
            return

        if path == '/api/sequential':
            vals = [float(v) for v in body.get('joints_deg', [0, 0, 0, 0, 0])]
            violations = check_joint_limits(vals, JOINT_NAMES)
            if violations:
                self._send_json({'status': 'error', 'msg': '; '.join(violations)}, 400)
                return
            delay = float(body.get('delay', 0.8))
            if not self.node_ref.start_background_task('sequential', self.node_ref.run_sequential, vals, delay):
                self._send_json({'status': 'error', 'msg': 'Ya hay una tarea en ejecucion.'}, 409)
                return
            self._send_json({'status': 'ok'})
            return

        if path == '/api/interpolate':
            q_start = [float(v) for v in body.get('q_start', [0, 0, 0, 0, 0])]
            q_end = [float(v) for v in body.get('q_end', [85, -20, 55, 25, 0])]
            violations = check_joint_limits(q_start) + check_joint_limits(q_end)
            if violations:
                self._send_json({'status': 'error', 'msg': '; '.join(violations)}, 400)
                return
            dur = max(0.5, float(body.get('duration', 3.0)))
            method = str(body.get('method', 'cubic'))
            n = max(15, int(dur * 30.0))
            dt = dur / n
            traj = interpolate_segment(q_start, q_end, n, method=method)
            vel = np.gradient(traj, dt, axis=0)
            acc = np.gradient(vel, dt, axis=0)
            if body.get('execute'):
                if not self.node_ref.start_background_task('interpolation', self.node_ref.run_interpolation, q_start, q_end, dur, method):
                    self._send_json({'status': 'error', 'msg': 'Ya hay una tarea en ejecucion.'}, 409)
                    return
            self._send_json({
                'status': 'ok',
                't': np.round(np.linspace(0, dur, n), 3).tolist(),
                'q': np.round(traj, 2).tolist(),
                'max_vel': round(float(np.max(np.abs(vel))), 2),
                'max_acc': round(float(np.max(np.abs(acc))), 2),
            })
            return

        if path == '/api/sinusoidal':
            joint = str(body.get('joint', 'shoulder'))
            q0 = float(body.get('q0', 0.0))
            amp = float(body.get('amp', 30.0))
            freq = float(body.get('freq', 0.25))
            periods = int(body.get('periods', 2))
            if joint not in JOINT_NAMES:
                self._send_json({'status': 'error', 'msg': 'Articulacion invalida'}, 400)
                return
            if not self.node_ref.start_background_task('sinusoidal', self.node_ref.run_sinusoidal, joint, q0, amp, freq, periods):
                self._send_json({'status': 'error', 'msg': 'Ya hay una tarea en ejecucion.'}, 409)
                return
            self._send_json({'status': 'ok'})
            return

        if path == '/api/poses':
            name = str(body.get('name', '')).strip()
            positions = body.get('positions')
            if not name:
                self._send_json({'status': 'error', 'msg': 'Nombre requerido'}, 400)
                return
            if not positions:
                q_cur = self.node_ref.get_current_deg_list()
                positions = {j: round(v, 2) for j, v in zip(JOINT_NAMES, q_cur)}
            violations = check_joint_limits([float(positions.get(j, 0.0)) for j in JOINT_NAMES], JOINT_NAMES)
            if violations:
                self._send_json({'status': 'error', 'msg': '; '.join(violations)}, 400)
                return
            with self.node_ref.poses_lock:
                self.node_ref.poses.append({'name': name, 'positions': positions})
                self.node_ref._save_poses()
                out = list(self.node_ref.poses)
            self._send_json({'status': 'ok', 'poses': out})
            return

        if path == '/api/poses/play':
            trans = max(0.5, float(body.get('transition_time', 2.0)))
            with self.node_ref.poses_lock:
                if not self.node_ref.poses:
                    self._send_json({'status': 'error', 'msg': 'No hay poses guardadas'}, 400)
                    return
            if not self.node_ref.start_background_task('teach_repeat', self.node_ref.run_poses_playback, trans):
                self._send_json({'status': 'error', 'msg': 'Ya hay una tarea en ejecucion.'}, 409)
                return
            self._send_json({'status': 'ok'})
            return

        if path in ('/api/tracing/preview', '/api/tracing/run'):
            shape = str(body.get('shape', 'triangle'))
            size = float(body.get('size', 0.06))
            theta_deg = float(body.get('theta_deg', 0.0))
            desired = generate_shape_points(shape, size=size)
            cur = [0.0, 0.0, 0.0, 0.0]
            joint_seq = []
            fk_pts = []
            marker_pts = []
            for x, y, z in desired:
                res = ik_solve(x, y, z, theta_deg=theta_deg, current_q_deg=cur, include_kit_offset=False)
                if res['selected']:
                    cur = res['selected']['q_deg']
                    joint_seq.append(list(cur) + [0.0])
                    fk_res = fk_dh(cur, include_kit_offset=False)
                    fk_pts.append([round(fk_res['y'] * 1000, 2), round(fk_res['z'] * 1000, 2)])
                    marker_pts.append([fk_res['x'], fk_res['y'], fk_res['z'] + KIT_Z_OFFSET])
            if path.endswith('/run') and joint_seq:
                if not self.node_ref.start_background_task('tracing', self.node_ref.run_tracing, joint_seq, marker_pts):
                    self._send_json({'status': 'error', 'msg': 'Ya hay una tarea en ejecucion.'}, 409)
                    return
            self._send_json({
                'status': 'ok',
                'desired_yz_mm': [[round(p[1] * 1000, 2), round(p[2] * 1000, 2)] for p in desired],
                'fk_yz_mm': fk_pts,
                'reachable_count': len(joint_seq),
                'total_count': len(desired),
            })
            return

        if path == '/api/choreography/play':
            fname = _safe_filename(str(body.get('filename', 'coreografia_pedro.yaml')), ('.yaml', '.yml'))
            data = body.get('data')
            if data is None:
                fpath = CHOREO_DIR / fname
                if not fpath.is_file():
                    self._send_json({'status': 'error', 'msg': 'Coreografia no encontrada'}, 404)
                    return
                data = yaml.safe_load(fpath.read_text(encoding='utf-8')) or {}
            report = validate_choreography(data)
            if not report['within_limits']:
                self._send_json({'status': 'error', 'msg': 'Hay poses fuera de limites seguros: ' + '; '.join(report['errors'])}, 400)
                return
            start_t = float(body.get('start_time', 0.0))
            spd = float(body.get('speed', 1.0))
            if not self.node_ref.start_background_task('choreography', self.node_ref.run_choreography, data, start_t, spd):
                self._send_json({'status': 'error', 'msg': 'Ya hay una tarea en ejecucion.'}, 409)
                return
            self._send_json({'status': 'ok', 'validation': report})
            return

        if path.startswith('/api/choreography/'):
            fname = _safe_filename(path.split('/api/choreography/', 1)[1], ('.yaml', '.yml'))
            data = body.get('data', body)
            CHOREO_DIR.mkdir(parents=True, exist_ok=True)
            (CHOREO_DIR / fname).write_text(
                yaml.safe_dump(data, sort_keys=False, allow_unicode=True),
                encoding='utf-8',
            )
            report = validate_choreography(data)
            self._send_json({'status': 'ok', 'filename': fname, 'validation': report})
            return

        self._send_json({'status': 'error', 'msg': 'Endpoint no encontrado'}, 404)

    def do_DELETE(self) -> None:
        path = unquote(urlparse(self.path).path)
        if path == '/api/poses':
            with self.node_ref.poses_lock:
                self.node_ref.poses.clear()
                self.node_ref._save_poses()
                out = []
            self._send_json({'status': 'ok', 'poses': out})
            return
        if path.startswith('/api/poses/'):
            try:
                idx = int(path.split('/')[-1])
            except ValueError:
                self._send_json({'status': 'error', 'msg': 'Indice invalido'}, 400)
                return
            with self.node_ref.poses_lock:
                if 0 <= idx < len(self.node_ref.poses):
                    self.node_ref.poses.pop(idx)
                    self.node_ref._save_poses()
                out = list(self.node_ref.poses)
            self._send_json({'status': 'ok', 'poses': out})
            return
        self._send_json({'status': 'error', 'msg': 'Ruta no encontrada'}, 404)


def main(args=None) -> None:
    parser = argparse.ArgumentParser(description='Lab 05 Web Studio')
    parser.add_argument('--port', type=int, default=0)
    cli_args, ros_args = parser.parse_known_args(args=args)

    rclpy.init(args=ros_args)
    node = WebStudioNode()
    port = cli_args.port if cli_args.port > 0 else node.port

    handler = partial(StudioHTTPHandler, node)
    server = ThreadingHTTPServer(('0.0.0.0', port), handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    node.get_logger().info(f'Lab 05 Web Studio activo en http://localhost:{port}')

    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.02)
            node.process_queue()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.stop_active_task()
        server.shutdown()
        server.server_close()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
