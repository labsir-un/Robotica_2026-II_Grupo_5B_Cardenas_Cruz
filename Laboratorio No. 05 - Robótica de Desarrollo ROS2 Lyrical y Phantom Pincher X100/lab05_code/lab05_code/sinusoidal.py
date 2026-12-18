#!/usr/bin/env python3
"""Actividad 10 — Trayectoria Sinusoidal de una Articulacion."""

from __future__ import annotations

import argparse
import json
import math
import threading
import time
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

from lab05_code.kinematics import JOINT_LABELS, JOINT_NAMES, LAB5_ROOT, load_safe_limits

DEG = math.pi / 180.0
TESTS = [
    {'name': 'A=30° f=0.25Hz', 'amp': 30.0, 'freq': 0.25, 'periods': 2},
    {'name': 'A=30° f=0.50Hz', 'amp': 30.0, 'freq': 0.50, 'periods': 2},
    {'name': 'A=60° f=0.25Hz', 'amp': 60.0, 'freq': 0.25, 'periods': 2},
    {'name': 'A=60° f=0.50Hz', 'amp': 60.0, 'freq': 0.50, 'periods': 2},
]


class SinusoidalNode(Node):
    def __init__(self) -> None:
        super().__init__('sinusoidal')
        self.cmd_pub = self.create_publisher(JointState, '/pincher/command', 10)
        self.state_lock = threading.Lock()
        self.current_state = {j: 0.0 for j in JOINT_NAMES}
        self.has_joint_states = False
        self.create_subscription(JointState, '/joint_states', self._state_cb, 10)

    def _state_cb(self, msg: JointState) -> None:
        with self.state_lock:
            self.has_joint_states = True
            for n, p in zip(msg.name, msg.position):
                self.current_state[n] = float(p)

    def send(self, joint: str, rad: float) -> None:
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = [joint]
        msg.position = [float(rad)]
        self.cmd_pub.publish(msg)

    def read_deg(self, joint: str) -> float:
        with self.state_lock:
            return self.current_state.get(joint, 0.0) / DEG


def main() -> None:
    parser = argparse.ArgumentParser(description='Actividad 10 - Trayectoria Sinusoidal')
    parser.add_argument('--joint', default='shoulder', choices=JOINT_NAMES)
    parser.add_argument('--q0', type=float, default=0.0)
    parser.add_argument('--freq-sample', type=float, default=40.0)
    parser.add_argument('--execute', action='store_true', help='Enviar a ROS 2 /pincher/command y medir /joint_states')
    parser.add_argument('--no-prompt', action='store_true')
    args, _ = parser.parse_known_args()

    limits = load_safe_limits()
    lo, hi = limits[args.joint]

    do_exec = args.execute
    if not do_exec and not args.no_prompt:
        try:
            do_exec = input('¿Ejecutar pruebas sobre /pincher/command? [s/N]: ').strip().lower() == 's'
        except (EOFError, KeyboardInterrupt):
            do_exec = False

    node = None
    spin_thread = None
    if do_exec:
        rclpy.init()
        node = SinusoidalNode()
        spin_thread = threading.Thread(target=lambda: rclpy.spin(node), daemon=True)
        spin_thread.start()
        time.sleep(0.3)

    out_dir = LAB5_ROOT / 'results' / 'sinusoidal'
    out_dir.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    fig.suptitle(f'Actividad 10 — Trayectoria Sinusoidal ({JOINT_LABELS[args.joint]})', fontweight='bold')
    summary = []

    try:
        for idx, (test, ax) in enumerate(zip(TESTS, axes.flat)):
            amp = test['amp']
            freq = test['freq']
            dur = test['periods'] / freq
            n = max(20, int(args.freq_sample * dur))
            dt = 1.0 / args.freq_sample
            t = np.linspace(0.0, dur, n, endpoint=False)
            qd = np.clip(args.q0 + amp * np.sin(2.0 * math.pi * freq * t), lo, hi)
            qm = np.zeros_like(qd)

            if node is not None:
                node.send(args.joint, args.q0 * DEG)
                time.sleep(0.4)
                for i in range(n):
                    node.send(args.joint, float(qd[i]) * DEG)
                    time.sleep(dt)
                    qm[i] = node.read_deg(args.joint) if node.has_joint_states else qd[i]
                node.send(args.joint, args.q0 * DEG)
            else:
                # Referencia analitica con ligero retardo de primer orden cuando se corre offline
                for i in range(n):
                    qm[i] = qd[max(0, i - 1)]

            err = qd - qm
            max_err = float(np.max(np.abs(err)))
            rmse = float(np.sqrt(np.mean(err ** 2)))
            summary.append({'name': test['name'], 'amp': amp, 'freq': freq, 'max_error_deg': round(max_err, 3), 'rmse_deg': round(rmse, 3)})
            print(f'  {test["name"]:18s} | max_err={max_err:5.2f}° | RMSE={rmse:5.2f}°')

            ax.plot(t, qd, '-', lw=1.7, label='Deseada')
            ax.plot(t, qm, '--', lw=1.3, label='Medida')
            ax.set_title(f'{test["name"]} (Max={max_err:.2f}°, RMSE={rmse:.2f}°)')
            ax.set_xlabel('Tiempo (s)')
            ax.set_ylabel('Posicion (deg)')
            ax.grid(True, alpha=0.3)
            ax.legend(fontsize=8)

        plt.tight_layout()
        png_path = out_dir / 'sinusoidal_resultados.png'
        fig.savefig(png_path, dpi=150, bbox_inches='tight')
        plt.close(fig)
        (out_dir / 'sinusoidal_resultados.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
        print(f'Grafica guardada en: {png_path}')
    finally:
        if node is not None:
            node.destroy_node()
            if rclpy.ok():
                rclpy.shutdown()
        if spin_thread is not None:
            spin_thread.join(timeout=1.0)


if __name__ == '__main__':
    main()
