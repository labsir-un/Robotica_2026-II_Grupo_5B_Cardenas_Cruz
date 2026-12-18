#!/usr/bin/env python3
"""Actividad 12 — Cinematica Inversa Analitica (codo arriba/abajo, limites y ejecucion)."""

from __future__ import annotations

import argparse
import time
from typing import List

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

from lab05_code.kinematics import JOINT_NAMES, fk_dh, ik_solve, interpolate_segment


TEST_POSES_MM = [
    ('Frontal medio', 180.0, 0.0, 120.0, 0.0),
    ('Lateral izq', 130.0, 90.0, 130.0, -15.0),
    ('Lateral der', 130.0, -90.0, 140.0, 10.0),
    ('Acercamiento bajo', 150.0, 30.0, 70.0, -45.0),
    ('Vertical alto', 70.0, 0.0, 260.0, 45.0),
    ('Fuera de alcance', 400.0, 0.0, 200.0, 0.0),
]


class IKRunnerNode(Node):
    def __init__(self) -> None:
        super().__init__('ik_runner')
        self.cmd_pub = self.create_publisher(JointState, '/pincher/command', 10)
        self.current_q = [0.0, 0.0, 0.0, 0.0, 0.0]

    def move_cubic(self, target_q4: List[float], duration: float = 1.5, rate_hz: float = 40.0) -> None:
        target = list(target_q4) + [0.0]
        n = max(10, int(duration * rate_hz))
        traj = interpolate_segment(self.current_q, target, n, method='cubic')
        dt = 1.0 / rate_hz
        for row in traj:
            msg = JointState()
            msg.header.stamp = self.get_clock().now().to_msg()
            msg.name = list(JOINT_NAMES)
            msg.position = [float(v) * 3.141592653589793 / 180.0 for v in row]
            self.cmd_pub.publish(msg)
            time.sleep(dt)
        self.current_q = target


def main() -> None:
    parser = argparse.ArgumentParser(description='Actividad 12 - Cinematica Inversa Analitica')
    parser.add_argument('--kit-offset', action='store_true', help='Coordenadas respecto a base_link KIT')
    parser.add_argument('--execute', action='store_true', help='Enviar las soluciones validas a /pincher/command')
    parser.add_argument('--no-prompt', action='store_true', help='Salir tras evaluar los puntos de prueba')
    args, _ = parser.parse_known_args()

    print('\n=== Actividad 12 — Cinematica Inversa Analitica (x, y, z, theta) ===')
    current_q = [0.0, 0.0, 0.0, 0.0]
    node = None
    if args.execute:
        rclpy.init()
        node = IKRunnerNode()

    try:
        for label, xm, ym, zm, th in TEST_POSES_MM:
            res = ik_solve(
                xm / 1000.0,
                ym / 1000.0,
                zm / 1000.0,
                theta_deg=th,
                current_q_deg=current_q,
                include_kit_offset=args.kit_offset,
            )
            print(f'\n[{label}] Objetivo: x={xm:.1f} mm, y={ym:.1f} mm, z={zm:.1f} mm, theta={th:.1f}°')
            if not res['solutions']:
                print(f'  NO ALCANZABLE: {res["reason"]}')
                continue

            for sol in res['solutions']:
                status = 'VALIDA' if sol['valid'] else f'DESCARTADA ({"; ".join(sol["violations"])})'
                q_fmt = ', '.join(f'{v:6.2f}°' for v in sol['q_deg'])
                print(
                    f'  - {sol["config"]:11s} | q=[{q_fmt}] | z_codo={sol["z_elbow_mm"]:5.1f} mm | '
                    f'err_FK={sol["fk_error_mm"]:.4f} mm | dist={sol["distance_to_current_deg"]:5.1f}° | {status}'
                )
            if res['selected']:
                sel = res['selected']
                print(f'  => Seleccionada (mas cercana): {sel["config"]} -> q={sel["q_deg"]}')
                current_q = sel['q_deg']
                if node is not None:
                    node.move_cubic(current_q)
            else:
                print(f'  => Sin solucion valida dentro de limites seguros: {res["reason"]}')

        if not args.no_prompt:
            print('\nModo interactivo: x(mm) y(mm) z(mm) theta(deg) [Enter vacio para salir]')
            while True:
                try:
                    raw = input('x y z theta > ').strip()
                    if not raw:
                        break
                    vals = [float(v) for v in raw.replace(',', ' ').split()]
                    xm, ym, zm = vals[0], vals[1], vals[2]
                    th = vals[3] if len(vals) >= 4 else 0.0
                    res = ik_solve(xm / 1000.0, ym / 1000.0, zm / 1000.0, th, current_q, args.kit_offset)
                    if not res['solutions']:
                        print(f'  NO ALCANZABLE: {res["reason"]}')
                        continue
                    for sol in res['solutions']:
                        print(f'  {sol["config"]:11s}: q={sol["q_deg"]} valid={sol["valid"]} err={sol["fk_error_mm"]}mm')
                    if res['selected']:
                        current_q = res['selected']['q_deg']
                        chk = fk_dh(current_q, include_kit_offset=args.kit_offset)
                        print(f'  Seleccionada: {res["selected"]["config"]} -> FK=({chk["x_mm"]:.2f}, {chk["y_mm"]:.2f}, {chk["z_mm"]:.2f}) mm')
                        if node is not None:
                            node.move_cubic(current_q)
                except (EOFError, KeyboardInterrupt):
                    break
                except Exception as exc:
                    print(f'  Error: {exc}')
    finally:
        if node is not None:
            node.move_cubic([0.0, 0.0, 0.0, 0.0])
            node.destroy_node()
            if rclpy.ok():
                rclpy.shutdown()


if __name__ == '__main__':
    main()
