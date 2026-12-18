#!/usr/bin/env python3
"""Actividad 3 — Medicion de mallas STL y generacion del diagrama geometrico DH."""

from __future__ import annotations

import os
import struct
from pathlib import Path
from typing import Dict, Tuple

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

from lab05_code.kinematics import (
    DH_TABLE,
    KIT_Z_OFFSET,
    L1,
    L2,
    L3,
    L4,
    LAB5_ROOT,
)


def read_stl_bbox_mm(path: Path) -> Tuple[Tuple[float, float, float], Tuple[float, float, float], int]:
    """Lee un archivo STL binario o ASCII y retorna (min_xyz, max_xyz, n_triangulos)."""
    raw = path.read_bytes()
    if len(raw) >= 84:
        tri_count = struct.unpack('<I', raw[80:84])[0]
        expected_len = 84 + tri_count * 50
        if expected_len == len(raw) and tri_count > 0:
            xs, ys, zs = [], [], []
            for idx in range(tri_count):
                base = 84 + idx * 50 + 12
                vals = struct.unpack('<9f', raw[base:base + 36])
                xs.extend((vals[0], vals[3], vals[6]))
                ys.extend((vals[1], vals[4], vals[7]))
                zs.extend((vals[2], vals[5], vals[8]))
            return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs)), tri_count

    # Fallback ASCII STL
    xs, ys, zs = [], [], []
    for line in raw.decode('utf-8', errors='ignore').splitlines():
        parts = line.strip().split()
        if len(parts) == 4 and parts[0] == 'vertex':
            xs.append(float(parts[1]))
            ys.append(float(parts[2]))
            zs.append(float(parts[3]))
    if not xs:
        return (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), 0
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs)), len(xs) // 3


def generate_dh_diagram(output_path: Path) -> None:
    """Genera diagrama geometrico acotado con ejes de movimiento y marcos DH."""
    fig, ax = plt.subplots(figsize=(12.5, 7.5))
    ax.set_facecolor('#fbfcfe')

    # Coordenadas del perfil lateral en mm (plano X-Z con brazo en HOME vertical)
    z0 = 0.0
    z1 = L1 * 1000.0
    z2 = (L1 + L2) * 1000.0
    z3 = (L1 + L2 + L3) * 1000.0
    z4 = (L1 + L2 + L3 + L4) * 1000.0

    # Base fija / mesa
    ax.plot([-95, 115], [0, 0], color='#2d3748', linewidth=3)
    for hx in range(-85, 115, 18):
        ax.plot([hx, hx - 10], [0, -10], color='#718096', linewidth=1)
    ax.add_patch(patches.Rectangle((-33, 0), 66, 38, facecolor='#edf2f7', edgecolor='#2d3748', lw=1.5))
    ax.text(0, 19, 'Base + Servo ID 1\n(waist, q1)', ha='center', va='center', fontsize=8.5, fontweight='bold')

    # Cadena cinematica vertical
    ax.plot([0, 0], [38, z4], color='#1a365d', linewidth=4.5, zorder=2)

    joints = [
        (0, z1, 'J2: Hombro (ID 2)\nZ1 sale del plano\nX1 = radial', '#2b6cb0'),
        (0, z2, 'J3: Codo (ID 3)\nZ2 sale del plano', '#2b6cb0'),
        (0, z3, 'J4: Muneca (ID 4)\nZ3 sale del plano', '#2b6cb0'),
    ]
    for x, y, label, col in joints:
        ax.scatter([x], [y], s=140, color=col, edgecolor='white', linewidth=2, zorder=4)
        ax.text(14, y, label, va='center', ha='left', fontsize=8.5, color='#1a202c')

    # Pinza (TCP)
    ax.plot([-14, 14], [z4 - 38, z4 - 38], color='#2d3748', lw=2.5)
    ax.plot([-14, -14], [z4 - 38, z4], color='#2d3748', lw=2.5)
    ax.plot([14, 14], [z4 - 38, z4], color='#2d3748', lw=2.5)
    ax.scatter([0], [z4], s=130, marker='*', color='#c53030', zorder=5)
    ax.text(18, z4 - 5, f'TCP / end_effector\n(Z = {z4:.1f} mm desde arm_base_link\n+{KIT_Z_OFFSET*1000:.1f} mm con base KIT)',
            va='center', ha='left', fontsize=8.5, color='#c53030', fontweight='bold')

    # Cotas de longitud
    dim_x = -62
    segments = [
        (z0, z1, f'L1 = {L1*1000:.1f} mm'),
        (z1, z2, f'L2 = {L2*1000:.1f} mm'),
        (z2, z3, f'L3 = {L3*1000:.1f} mm'),
        (z3, z4, f'L4 = {L4*1000:.1f} mm'),
    ]
    for za, zb, txt in segments:
        ax.annotate('', xy=(dim_x, zb), xytext=(dim_x, za),
                    arrowprops=dict(arrowstyle='<->', color='#2f855a', lw=1.6))
        ax.plot([dim_x - 6, 0], [zb, zb], ':', color='#cbd5e0', lw=0.9)
        ax.text(dim_x - 6, (za + zb) / 2.0, txt, ha='right', va='center', fontsize=9,
                color='#22543d', fontweight='bold')

    # Ejes marco base
    ax.annotate('', xy=(35, z0 + 5), xytext=(0, z0 + 5),
                arrowprops=dict(arrowstyle='->', color='#c53030', lw=1.8))
    ax.text(38, z0 + 5, 'X0', color='#c53030', fontsize=9, fontweight='bold', va='center')
    ax.annotate('', xy=(0, 62), xytext=(0, 38),
                arrowprops=dict(arrowstyle='->', color='#2b6cb0', lw=1.8))
    ax.text(-36, 46, 'Z0 (q1)', color='#2b6cb0', fontsize=8.5, fontweight='bold', ha='right')

    # Caja tabla DH
    dh_lines = ['Tabla DH Estandar (Bioloid PX100):', 'i | theta_i   | d_i(mm) | a_i(mm) | alpha_i']
    for row in DH_TABLE:
        dh_lines.append(
            f"{row['joint']} | {row['theta']:9s} | {row['d']*1000:7.1f} | {row['a']*1000:7.1f} | {math.degrees(row['alpha']):+6.1f}°"
        )
    dh_lines.append(f'Alcance radial max (L2+L3+L4): {(L2+L3+L4)*1000:.1f} mm')
    dh_lines.append(f'Alcance vertical max (L1..L4): {z4:.1f} mm')
    ax.text(
        0.98, 0.45, '\n'.join(dh_lines),
        transform=ax.transAxes,
        ha='right', va='center',
        fontsize=8.5, family='monospace',
        bbox=dict(boxstyle='round,pad=0.6', facecolor='#edf2f7', edgecolor='#cbd5e0'),
    )

    ax.set_xlim(-145, 445)
    ax.set_ylim(-25, z4 + 35)
    ax.set_aspect('equal')
    ax.set_title('Actividad 3 — Diagrama Geometrico y Marcos DH del Phantom X Pincher X100',
                 fontsize=12, fontweight='bold', color='#1a365d', pad=12)
    ax.set_xlabel('Eje radial X (mm)')
    ax.set_ylabel('Altura Z (mm)')
    ax.grid(True, alpha=0.25)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=160, bbox_inches='tight')
    plt.close(fig)


def main() -> None:
    import math as _m  # ensure available
    del _m
    mesh_root = LAB5_ROOT / 'pincher_description' / 'meshes'
    print('=== Actividad 3: Medicion de Mallas STL (Phantom X Pincher X100) ===')
    targets = [
        mesh_root / 'px100_1_base.stl',
        mesh_root / 'px100_2_shoulder.stl',
        mesh_root / 'px100_3_upper_arm.stl',
        mesh_root / 'px100_4_forearm.stl',
        mesh_root / 'px100_5_gripper.stl',
        mesh_root / 'px100_8_gripper_finger.stl',
        mesh_root / 'STL' / 'caseBaseRobot.stl',
        mesh_root / 'STL' / 'baseElementosFijos.stl',
    ]
    for path in targets:
        if not path.is_file():
            continue
        mn, mx, n_tri = read_stl_bbox_mm(path)
        dx, dy, dz = mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]
        print(f'  {path.name:30s} | tris={n_tri:6d} | size=({dx:6.2f} x {dy:6.2f} x {dz:6.2f}) mm')

    print('\nParametros geometricos adoptados (modelo Bioloid KIT):')
    print(f'  Altura base -> hombro (L1):     {L1*1000:.1f} mm (+ {KIT_Z_OFFSET*1000:.1f} mm sobre mesa KIT)')
    print(f'  Eslabon brazo superior (L2):    {L2*1000:.1f} mm')
    print(f'  Eslabon antebrazo (L3):         {L3*1000:.1f} mm')
    print(f'  Muneca -> TCP (L4):             {L4*1000:.1f} mm')
    print(f'  Alcance radial maximo:          {(L2+L3+L4)*1000:.1f} mm')
    print(f'  Alcance vertical maximo:        {(L1+L2+L3+L4)*1000:.1f} mm')

    out_png = LAB5_ROOT / 'Plano_Lab5' / 'diagrama_dh_dimensiones.png'
    generate_dh_diagram(out_png)
    print(f'\nDiagrama geometrico DH guardado en: {out_png}')


import math  # used inside generate_dh_diagram

if __name__ == '__main__':
    main()
