#!/usr/bin/env python3
"""Actividad 5 — Calibracion de Cero y Error Articular."""

from __future__ import annotations

import argparse
import math
import threading
import time
from pathlib import Path
from typing import Dict, List

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import yaml

from lab05_code.kinematics import JOINT_LABELS, JOINT_NAMES, LAB5_ROOT, load_safe_limits

DEG = math.pi / 180.0

TEST_POSITIONS_DEG: Dict[str, List[float]] = {
    'waist': [-60.0, -30.0, 0.0, 30.0, 60.0],
    'shoulder': [-30.0, -15.0, 0.0, 30.0, 60.0],
    'elbow': [-60.0, -30.0, 0.0, 30.0, 60.0],
    'wrist': [-60.0, -30.0, 0.0, 30.0, 60.0],
    'gripper': [-30.0, -15.0, 0.0, 15.0, 30.0],
}


class CalibrationNode(Node):
    def __init__(self) -> None:
        super().__init__('calibration')
        self.cmd_pub = self.create_publisher(JointState, '/pincher/command', 10)
        self.lock = threading.Lock()
        self.state = {j: 0.0 for j in JOINT_NAMES}
        self.has_state = False
        self.create_subscription(JointState, '/joint_states', self._state_cb, 10)

    def _state_cb(self, msg: JointState) -> None:
        with self.lock:
            self.has_state = True
            for n, p in zip(msg.name, msg.position):
                self.state[n] = float(p)

    def send(self, joint: str, deg_val: float) -> None:
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = [joint]
        msg.position = [float(deg_val) * DEG]
        self.cmd_pub.publish(msg)

    def read_deg(self, joint: str) -> float:
        with self.lock:
            return self.state.get(joint, 0.0) / DEG

    def wait_settle(self, joint: str, target_deg: float, timeout: float = 2.5) -> float:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            rclpy.spin_once(self, timeout_sec=0.05)
            cur = self.read_deg(joint)
            if self.has_state and abs(cur - target_deg) <= 2.0:
                time.sleep(0.15)
                rclpy.spin_once(self, timeout_sec=0.02)
                return self.read_deg(joint)
        return self.read_deg(joint) if self.has_state else target_deg


def save_plots(results: Dict[str, Dict], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for j, data in results.items():
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
        q_des = data['desired_deg']
        q_med = data['measured_deg']
        errs = data['errors_deg']
        idx = np.arange(len(q_des))

        ax1.plot(idx, q_des, 'o-', label='Deseada (deg)')
        ax1.plot(idx, q_med, 's--', label='Medida (deg)')
        ax1.set_title(f'Calibracion {data["label"]} ({j})')
        ax1.set_ylabel('Posicion (deg)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        ax2.bar(idx, errs, color='#2b6cb0', alpha=0.8)
        ax2.axhline(data['zero_offset_deg'], color='#e53e3e', linestyle='--', label=f'Offset={data["zero_offset_deg"]:+.2f}°')
        ax2.set_xlabel('Indice de muestra')
        ax2.set_ylabel('Error e_q (deg)')
        ax2.legend()
        ax2.grid(True, alpha=0.3)

        plt.tight_layout()
        fig.savefig(out_dir / f'calibracion_{j}.png', dpi=140, bbox_inches='tight')
        plt.close(fig)

    # Resumen
    fig, ax = plt.subplots(figsize=(10, 5))
    labels = [results[j]['label'] for j in JOINT_NAMES]
    max_e = [results[j]['max_error_deg'] for j in JOINT_NAMES]
    avg_e = [results[j]['avg_error_deg'] for j in JOINT_NAMES]
    x = np.arange(len(JOINT_NAMES))
    ax.bar(x - 0.18, max_e, width=0.35, label='Error maximo |e_q| (deg)')
    ax.bar(x + 0.18, avg_e, width=0.35, label='Error promedio e_q (deg)')
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel('Error (deg)')
    ax.set_title('Actividad 5 — Resumen de Error Articular')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    fig.savefig(out_dir / 'calibracion_resumen.png', dpi=140, bbox_inches='tight')
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description='Actividad 5 - Calibracion de cero y error articular')
    parser.add_argument('--motor-model', default='ax12a', choices=['ax12a', 'xl430'])
    parser.add_argument('--offline-demo', action='store_true', help='Simula lectura sin ROS 2 activo')
    args, _ = parser.parse_known_args()

    limits = load_safe_limits()
    results: Dict[str, Dict] = {}
    raw_center = 512 if args.motor_model == 'ax12a' else 2048
    units_per_deg = (1023.0 / 300.0) if args.motor_model == 'ax12a' else (4095.0 / 360.0)

    node = None
    if not args.offline_demo:
        rclpy.init()
        node = CalibrationNode()

    try:
        for j in JOINT_NAMES:
            lo, hi = limits[j]
            pts = [max(lo, min(hi, p)) for p in TEST_POSITIONS_DEG[j]]
            measured = []
            for p in pts:
                if node is not None:
                    node.send(j, p)
                    m = node.wait_settle(j, p)
                else:
                    m = p
                measured.append(round(float(m), 3))
            if node is not None:
                node.send(j, 0.0)
                time.sleep(0.6)

            errs = [round(d - m, 3) for d, m in zip(pts, measured)]
            avg_err = float(np.mean(errs))
            max_err = float(np.max(np.abs(errs)))
            raw_off = int(round(avg_err * units_per_deg))
            results[j] = {
                'label': JOINT_LABELS[j],
                'desired_deg': pts,
                'measured_deg': measured,
                'errors_deg': errs,
                'max_error_deg': round(max_err, 3),
                'avg_error_deg': round(avg_err, 3),
                'zero_offset_deg': round(avg_err, 3),
                'recommended_home_raw': int(raw_center + raw_off),
            }
            print(
                f'  {JOINT_LABELS[j]:8s} | max_err={max_err:5.2f}° | '
                f'avg_err={avg_err:+6.2f}° | home_raw={raw_center + raw_off}'
            )

        out_dir = LAB5_ROOT / 'results' / 'calibration'
        save_plots(results, out_dir)
        (out_dir / 'calibracion_resultados.yaml').write_text(
            yaml.safe_dump(results, sort_keys=False, allow_unicode=True),
            encoding='utf-8',
        )
        rec = {
            'motor_model': args.motor_model,
            'home_positions': [results[j]['recommended_home_raw'] for j in JOINT_NAMES],
            'offsets_deg': {j: results[j]['zero_offset_deg'] for j in JOINT_NAMES},
        }
        (out_dir / 'offsets_recomendados.yaml').write_text(
            yaml.safe_dump(rec, sort_keys=False, allow_unicode=True),
            encoding='utf-8',
        )
        print(f'Resultados y graficas de calibracion guardados en: {out_dir}')
    finally:
        if node is not None:
            node.destroy_node()
            if rclpy.ok():
                rclpy.shutdown()


if __name__ == '__main__':
    main()
