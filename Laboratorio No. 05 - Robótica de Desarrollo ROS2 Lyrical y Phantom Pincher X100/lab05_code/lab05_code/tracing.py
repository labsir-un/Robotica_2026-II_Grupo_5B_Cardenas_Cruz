#!/usr/bin/env python3
"""Actividad 14 — Trazado de Figuras (Triangulo, Cuadrado, Circulo e Iniciales)."""

from __future__ import annotations

import argparse
import math
import time
from pathlib import Path
from typing import List, Tuple

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import rclpy
from geometry_msgs.msg import Point
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import JointState
from visualization_msgs.msg import Marker

from lab05_code.kinematics import JOINT_NAMES, LAB5_ROOT, fk_dh, ik_solve

DEG = math.pi / 180.0


def generate_shape_points(
    shape: str,
    size: float = 0.06,
    x_plane: float = 0.165,
    center_z: float = 0.140,
    n_per_edge: int = 25,
) -> List[Tuple[float, float, float]]:
    """Genera trayectoria cartesiana (x, y, z) en el marco arm_base_link (m)."""
    key = shape.strip().lower()
    pts: List[Tuple[float, float, float]] = []

    if key == 'triangle':
        h = size * math.sqrt(3.0) / 2.0
        verts = [(0.0, 2.0 * h / 3.0), (-size / 2.0, -h / 3.0), (size / 2.0, -h / 3.0)]
        for i in range(len(verts)):
            y0, z0 = verts[i]
            y1, z1 = verts[(i + 1) % len(verts)]
            for s in range(n_per_edge + (1 if i == len(verts) - 1 else 0)):
                f = s / n_per_edge
                pts.append((x_plane, y0 + (y1 - y0) * f, center_z + z0 + (z1 - z0) * f))
        return pts

    if key == 'square':
        hs = size / 2.0
        verts = [(-hs, -hs), (hs, -hs), (hs, hs), (-hs, hs)]
        for i in range(len(verts)):
            y0, z0 = verts[i]
            y1, z1 = verts[(i + 1) % len(verts)]
            for s in range(n_per_edge + (1 if i == len(verts) - 1 else 0)):
                f = s / n_per_edge
                pts.append((x_plane, y0 + (y1 - y0) * f, center_z + z0 + (z1 - z0) * f))
        return pts

    if key == 'circle':
        r = size / 2.0
        total = max(48, n_per_edge * 3)
        for s in range(total + 1):
            ang = 2.0 * math.pi * (s / total)
            pts.append((x_plane, r * math.cos(ang), center_z + r * math.sin(ang)))
        return pts

    if key == 'initials':
        # Iniciales A G (Grupo 5B) en plano Y-Z, retirando X -20mm entre trazos
        x_draw = x_plane
        x_lift = x_plane - 0.025
        strokes = [
            # Letra A (izquierda)
            [(-0.048, -0.025), (-0.032, 0.025), (-0.016, -0.025)],
            [(-0.042, -0.002), (-0.022, -0.002)],
            # Letra G (derecha)
            [(0.044, 0.020), (0.026, 0.025), (0.014, 0.015), (0.014, -0.015), (0.028, -0.025), (0.046, -0.018), (0.046, 0.000), (0.032, 0.000)],
        ]
        for stroke in strokes:
            y0, z0 = stroke[0]
            pts.append((x_lift, y0, center_z + z0))
            pts.append((x_draw, y0, center_z + z0))
            for idx in range(len(stroke) - 1):
                ya, za = stroke[idx]
                yb, zb = stroke[idx + 1]
                for s in range(1, 12):
                    f = s / 11.0
                    pts.append((x_draw, ya + (yb - ya) * f, center_z + za + (zb - za) * f))
            yl, zl = stroke[-1]
            pts.append((x_lift, yl, center_z + zl))
        return pts

    raise ValueError(f'Figura no soportada: {shape}')


def solve_tracing_trajectory(shape: str, size: float = 0.06, theta_deg: float = 0.0):
    desired = generate_shape_points(shape, size=size)
    current_q = [0.0, 0.0, 0.0, 0.0]
    joint_seq: List[List[float]] = []
    fk_pts: List[Tuple[float, float, float]] = []

    for x, y, z in desired:
        res = ik_solve(x, y, z, theta_deg=theta_deg, current_q_deg=current_q, include_kit_offset=False)
        if not res['selected']:
            continue
        current_q = res['selected']['q_deg']
        joint_seq.append(list(current_q) + [0.0])
        fk_res = fk_dh(current_q, include_kit_offset=False)
        fk_pts.append((fk_res['x'], fk_res['y'], fk_res['z']))
    return desired, joint_seq, fk_pts


class TracingNode(Node):
    def __init__(self) -> None:
        super().__init__('tracing')
        self.cmd_pub = self.create_publisher(JointState, '/pincher/command', 10)
        qos = QoSProfile(
            depth=5,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
        )
        self.marker_pub = self.create_publisher(Marker, '/tcp_trajectory', qos)

    def send(self, q_deg: List[float]) -> None:
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = list(JOINT_NAMES)
        msg.position = [float(v) * DEG for v in q_deg]
        self.cmd_pub.publish(msg)

    def publish_marker(self, pts: List[Tuple[float, float, float]], kit_z_offset: float = 0.070) -> None:
        marker = Marker()
        marker.header.frame_id = 'base_link'
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = 'tcp_traj'
        marker.id = 0
        marker.type = Marker.LINE_STRIP
        marker.action = Marker.ADD
        marker.pose.orientation.w = 1.0
        marker.scale.x = 0.005
        marker.color.r = 0.1
        marker.color.g = 0.75
        marker.color.b = 0.95
        marker.color.a = 1.0
        for x, y, z in pts:
            marker.points.append(Point(x=float(x), y=float(y), z=float(z + kit_z_offset)))
        self.marker_pub.publish(marker)


def main() -> None:
    parser = argparse.ArgumentParser(description='Actividad 14 - Trazado de Figuras')
    parser.add_argument('--shape', default='triangle', choices=['triangle', 'square', 'circle', 'initials'])
    parser.add_argument('--size', type=float, default=0.06)
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--no-prompt', action='store_true')
    args, _ = parser.parse_known_args()

    desired, joint_seq, fk_pts = solve_tracing_trajectory(args.shape, size=args.size)
    print(f'Figura "{args.shape}": {len(desired)} puntos generados, {len(joint_seq)} puntos IK validos.')

    out_dir = LAB5_ROOT / 'results' / 'tracing'
    out_dir.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    ax.plot([p[1] * 1000 for p in desired], [p[2] * 1000 for p in desired], 'b-', lw=2, label='Deseada (Y-Z)')
    if fk_pts:
        ax.plot([p[1] * 1000 for p in fk_pts], [p[2] * 1000 for p in fk_pts], 'r--', lw=1.5, label='FK(IK) (Y-Z)')
    ax.set_title(f'Actividad 14 — Trazado: {args.shape}')
    ax.set_xlabel('Y (mm)')
    ax.set_ylabel('Z (mm)')
    ax.set_aspect('equal')
    ax.grid(True, alpha=0.3)
    ax.legend()
    out_png = out_dir / f'trazado_{args.shape}.png'
    fig.savefig(out_png, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f'Grafica guardada en: {out_png}')

    do_exec = args.execute
    if not do_exec and not args.no_prompt:
        try:
            do_exec = input('¿Ejecutar trazado en ROS 2 / RViz2? [s/N]: ').strip().lower() == 's'
        except (EOFError, KeyboardInterrupt):
            do_exec = False

    if do_exec and joint_seq:
        rclpy.init()
        node = TracingNode()
        try:
            node.publish_marker(fk_pts)
            node.send(joint_seq[0])
            time.sleep(0.8)
            for q in joint_seq:
                node.send(q)
                time.sleep(0.04)
            time.sleep(0.5)
            node.send([0.0, 0.0, 0.0, 0.0, 0.0])
        finally:
            node.destroy_node()
            if rclpy.ok():
                rclpy.shutdown()


if __name__ == '__main__':
    main()
