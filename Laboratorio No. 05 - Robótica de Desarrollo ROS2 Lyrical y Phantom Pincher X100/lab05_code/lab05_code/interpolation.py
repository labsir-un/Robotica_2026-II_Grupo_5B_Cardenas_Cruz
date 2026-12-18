#!/usr/bin/env python3
"""Actividad 9 — Interpolacion Lineal, Cubica y Quintica de Trayectorias."""

from __future__ import annotations

import argparse
import math
import time
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

from lab05_code.kinematics import JOINT_LABELS, JOINT_NAMES, LAB5_ROOT, interpolate_segment

DEG = math.pi / 180.0
CONFIG_A = [0.0, 0.0, 0.0, 0.0, 0.0]
CONFIG_B = [85.0, -20.0, 55.0, 25.0, 0.0]


class InterpolationNode(Node):
    def __init__(self) -> None:
        super().__init__('interpolation')
        self.cmd_pub = self.create_publisher(JointState, '/pincher/command', 10)

    def send(self, q_deg) -> None:
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = list(JOINT_NAMES)
        msg.position = [float(v) * DEG for v in q_deg]
        self.cmd_pub.publish(msg)


def compute_metrics(q: np.ndarray, dt: float):
    vel = np.gradient(q, dt, axis=0)
    acc = np.gradient(vel, dt, axis=0)
    jerk = np.gradient(acc, dt, axis=0)
    return vel, acc, jerk


def plot_comparison(t, q_lin, q_cub, q_qui, dt: float, out_path: Path) -> None:
    v_lin, a_lin, _ = compute_metrics(q_lin, dt)
    v_cub, a_cub, _ = compute_metrics(q_cub, dt)
    v_qui, a_qui, _ = compute_metrics(q_qui, dt)

    n_j = len(JOINT_NAMES)
    fig, axes = plt.subplots(n_j, 3, figsize=(15, 2.7 * n_j), sharex=True)
    fig.suptitle('Actividad 9 — Comparacion de Interpolacion Lineal vs. Cubica vs. Quintica', fontweight='bold', fontsize=13)

    for i in range(n_j):
        lbl = JOINT_LABELS[JOINT_NAMES[i]]
        axes[i, 0].plot(t, q_lin[:, i], '--', color='#2b6cb0', lw=1.5, label='Lineal')
        axes[i, 0].plot(t, q_cub[:, i], '-', color='#e53e3e', lw=1.7, label='Cubica')
        axes[i, 0].plot(t, q_qui[:, i], ':', color='#2f855a', lw=1.8, label='Quintica')
        axes[i, 0].set_ylabel(f'{lbl} (deg)')
        axes[i, 0].grid(True, alpha=0.3)

        axes[i, 1].plot(t, v_lin[:, i], '--', color='#2b6cb0', lw=1.5)
        axes[i, 1].plot(t, v_cub[:, i], '-', color='#e53e3e', lw=1.7)
        axes[i, 1].plot(t, v_qui[:, i], ':', color='#2f855a', lw=1.8)
        axes[i, 1].set_ylabel('Vel (deg/s)')
        axes[i, 1].grid(True, alpha=0.3)

        axes[i, 2].plot(t, a_lin[:, i], '--', color='#2b6cb0', lw=1.5)
        axes[i, 2].plot(t, a_cub[:, i], '-', color='#e53e3e', lw=1.7)
        axes[i, 2].plot(t, a_qui[:, i], ':', color='#2f855a', lw=1.8)
        axes[i, 2].set_ylabel('Acc (deg/s^2)')
        axes[i, 2].grid(True, alpha=0.3)

        if i == 0:
            axes[i, 0].set_title('Posicion')
            axes[i, 1].set_title('Velocidad')
            axes[i, 2].set_title('Aceleracion')
            axes[i, 0].legend(fontsize=8)

    for col in range(3):
        axes[-1, col].set_xlabel('Tiempo (s)')

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150, bbox_inches='tight')
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description='Actividad 9 - Interpolacion de Trayectorias')
    parser.add_argument('--duration', type=float, default=3.0)
    parser.add_argument('--freq', type=float, default=50.0)
    parser.add_argument('--execute', action='store_true', help='Enviar trayectorias por /pincher/command')
    parser.add_argument('--no-prompt', action='store_true', help='No solicitar confirmacion por consola')
    args, _ = parser.parse_known_args()

    n = max(10, int(args.duration * args.freq))
    dt = 1.0 / args.freq
    t = np.linspace(0.0, args.duration, n)

    q_lin = interpolate_segment(CONFIG_A, CONFIG_B, n, 'linear')
    q_cub = interpolate_segment(CONFIG_A, CONFIG_B, n, 'cubic')
    q_qui = interpolate_segment(CONFIG_A, CONFIG_B, n, 'quintic')

    for name, q in [('Lineal', q_lin), ('Cubica', q_cub), ('Quintica', q_qui)]:
        v, a, j = compute_metrics(q, dt)
        print(
            f'  {name:8s} -> Vel max={np.max(np.abs(v)):6.2f} deg/s | '
            f'Acc max={np.max(np.abs(a)):7.2f} deg/s^2 | Jerk max={np.max(np.abs(j)):8.1f} deg/s^3'
        )

    out_png = LAB5_ROOT / 'results' / 'interpolation' / 'interpolacion_comparativa.png'
    plot_comparison(t, q_lin, q_cub, q_qui, dt, out_png)
    print(f'Grafica comparativa guardada en: {out_png}')

    do_exec = args.execute
    if not do_exec and not args.no_prompt:
        try:
            do_exec = input('¿Ejecutar en el robot via /pincher/command? [s/N]: ').strip().lower() == 's'
        except (EOFError, KeyboardInterrupt):
            do_exec = False

    if do_exec:
        rclpy.init()
        node = InterpolationNode()
        try:
            for label, traj in [('LINEAL', q_lin), ('CUBICA', q_cub), ('QUINTICA', q_qui)]:
                print(f'Ejecutando trayectoria {label}...')
                node.send(CONFIG_A)
                time.sleep(0.8)
                for row in traj:
                    node.send(row)
                    time.sleep(dt)
                time.sleep(0.5)
            node.send(CONFIG_A)
        finally:
            node.destroy_node()
            if rclpy.ok():
                rclpy.shutdown()


if __name__ == '__main__':
    main()
