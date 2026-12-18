#!/usr/bin/env python3
"""Actividad 11 — Cinematica Directa por Parametros Denavit-Hartenberg."""

from __future__ import annotations

import argparse
import math

from lab05_code.kinematics import ACT7_CONFIGS, DH_TABLE, fk_dh


def print_dh_table() -> None:
    print('\n=== Tabla de Parametros Denavit-Hartenberg Estandar (arm_base_link -> TCP) ===')
    print(f'{"Eslabon":>7s} | {"Articulacion":>12s} | {"theta_i":>10s} | {"d_i (mm)":>9s} | {"a_i (mm)":>9s} | {"alpha_i":>8s}')
    print('-' * 68)
    for row in DH_TABLE:
        print(
            f'{row["joint"]:7d} | {row["name"]:>12s} | {row["theta"]:>10s} | '
            f'{row["d"]*1000:9.2f} | {row["a"]*1000:9.2f} | {math.degrees(row["alpha"]):+7.1f}°'
        )


def evaluate_act7(include_kit: bool = False) -> None:
    label = 'base_link (KIT)' if include_kit else 'arm_base_link'
    print(f'\n=== Evaluacion Cinematica Directa — Configuraciones Actividad 7 ({label}) ===')
    print(
        f'{"Config":18s} | {"q [q1, q2, q3, q4] (deg)":26s} | '
        f'{"x(mm)":>7s} {"y(mm)":>7s} {"z(mm)":>7s} | {"R":>6s} {"P":>6s} {"Y":>6s}'
    )
    print('-' * 96)
    for cfg in ACT7_CONFIGS:
        res = fk_dh(cfg['deg'][:4], include_kit_offset=include_kit)
        q_str = ', '.join(f'{v:5.0f}' for v in cfg['deg'][:4])
        print(
            f'{cfg["name"]:18s} | [{q_str}] | '
            f'{res["x_mm"]:7.2f} {res["y_mm"]:7.2f} {res["z_mm"]:7.2f} | '
            f'{res["roll"]:6.1f} {res["pitch"]:6.1f} {res["yaw"]:6.1f}'
        )


def main() -> None:
    parser = argparse.ArgumentParser(description='Actividad 11 - Cinematica Directa DH')
    parser.add_argument('--kit-offset', action='store_true', help='Incluir offset Z de la base KIT (+70 mm)')
    parser.add_argument('--no-prompt', action='store_true', help='Salir despues de imprimir la tabla')
    args, _ = parser.parse_known_args()

    print_dh_table()
    evaluate_act7(include_kit=args.kit_offset)

    if args.no_prompt:
        return

    print('\nModo interactivo: ingresa q1 q2 q3 q4 en grados (Enter vacio para salir):')
    while True:
        try:
            raw = input('q1 q2 q3 q4 > ').strip()
            if not raw:
                break
            q = [float(val) for val in raw.replace(',', ' ').split()[:4]]
            res = fk_dh(q, include_kit_offset=args.kit_offset)
            print(
                f'  TCP: x={res["x_mm"]:.2f} mm, y={res["y_mm"]:.2f} mm, z={res["z_mm"]:.2f} mm | '
                f'RPY=({res["roll"]:.2f}°, {res["pitch"]:.2f}°, {res["yaw"]:.2f}°) | '
                f'pitch_horiz={res["pitch_horiz_deg"]:.2f}°'
            )
        except (EOFError, KeyboardInterrupt):
            break
        except Exception as exc:
            print(f'  Entrada invalida: {exc}')


if __name__ == '__main__':
    main()
