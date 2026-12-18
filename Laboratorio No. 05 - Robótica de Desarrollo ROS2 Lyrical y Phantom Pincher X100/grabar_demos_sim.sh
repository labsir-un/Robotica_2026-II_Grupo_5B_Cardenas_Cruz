#!/usr/bin/env bash
set -euo pipefail

LAB5_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WS_DIR="$(cd "$LAB5_DIR/../.." && pwd)"

_load_ros_env() {
    if [[ ! -f /opt/ros/lyrical/setup.bash ]]; then
        echo "[ERROR] No se encontro /opt/ros/lyrical/setup.bash (ROS 2 Lyrical Luth)."
        exit 1
    fi
    set +u
    # shellcheck disable=SC1091
    source /opt/ros/lyrical/setup.bash
    export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
    if [[ -f "$WS_DIR/install/setup.bash" ]]; then
        # shellcheck disable=SC1091
        source "$WS_DIR/install/setup.bash"
    fi
    set -u
    export LAB5_ROOT="$LAB5_DIR"
}

_print_help() {
    cat <<EOF
============================================================
 Lab 05 — Ejecutor de Demos y Presentacion (Modo Simulacion)
============================================================
Uso: ./grabar_demos_sim.sh <subcomando> [opciones]

Subcomandos:
  launch                Inicia RViz2 + pincher_controller + Web Studio (puerto 5050)
  slides                Sirve las diapositivas en http://localhost:8090/presentacion/presentacion_lab05.html
  video1 [--quick]      Ejecuta en RViz2 las demos de Act 4, Act 7, Act 8, Act 13 y Act 14
  video2 [args...]      Cuenta regresiva 3-2-1 y ejecuta la coreografia completa (62 s + audio)
  help                  Muestra esta ayuda

Flujo recomendado para grabar:
  1) Terminal 1: ./grabar_demos_sim.sh launch
  2) Terminal 2: ./grabar_demos_sim.sh slides   (en navegador pulsa P para guion y F para pantalla completa)
  3) Terminal 3: ./grabar_demos_sim.sh video1   (graba Video 1: actividades)
  4) Terminal 3: ./grabar_demos_sim.sh video2   (graba Video 2: coreografia de 62 s)
EOF
}

CMD="${1:-help}"
if [[ $# -ge 1 ]]; then
    shift
fi

case "$CMD" in
    launch)
        _load_ros_env
        echo "[INFO] Lanzando simulacion RViz2 + controlador + Web Studio (use_hardware:=false)..."
        exec ros2 launch lab05_code lab05_full.launch.py use_hardware:=false "$@"
        ;;
    slides)
        echo "============================================================"
        echo " Servidor local de diapositivas Lab 05 (puerto 8090)"
        echo " Abre en tu navegador:"
        echo "   http://localhost:8090/presentacion/presentacion_lab05.html"
        echo ""
        echo " Atajos en la presentacion:"
        echo "   Flechas / Espacio : avanzar o retroceder diapositiva"
        echo "   F                 : pantalla completa (ideal para OBS)"
        echo "   P                 : abrir ventana de Presentador con guion y cronometro"
        echo "   N                 : mostrar/ocultar notas abajo"
        echo "   Ctrl + P          : exportar diapositivas a PDF"
        echo "============================================================"
        exec python3 -m http.server 8090 --bind 127.0.0.1 --directory "$LAB5_DIR"
        ;;
    video1)
        _load_ros_env
        echo "[INFO] Ejecutando secuencia completa para Video 1 (Act 4, 7, 8, 13 y 14)..."
        exec python3 - "$@" <<'PY'
import argparse
import math
import time
from pathlib import Path

import rclpy
from geometry_msgs.msg import Point
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, HistoryPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import JointState
from visualization_msgs.msg import Marker
import yaml

from lab05_code.kinematics import (
    ACT7_CONFIGS,
    JOINT_LABELS,
    JOINT_NAMES,
    LAB5_ROOT,
    interpolate_segment,
)
from lab05_code.tracing import solve_tracing_trajectory

DEG = math.pi / 180.0


class Video1Showcase(Node):
    def __init__(self, quick: bool = False) -> None:
        super().__init__('lab05_video1_showcase')
        self.quick = quick
        self.rate_hz = 35.0
        self.cmd_pub = self.create_publisher(JointState, '/pincher/command', 10)
        qos = QoSProfile(
            depth=5,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
        )
        self.marker_pub = self.create_publisher(Marker, '/tcp_trajectory', qos)
        self.current_q = [0.0, 0.0, 0.0, 0.0, 0.0]

    def send(self, q_deg) -> None:
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = list(JOINT_NAMES)
        msg.position = [float(v) * DEG for v in q_deg]
        self.cmd_pub.publish(msg)
        self.current_q = [float(v) for v in q_deg]

    def move_smooth(self, target_deg, duration: float) -> None:
        dur = max(0.08, duration * (0.12 if self.quick else 1.0))
        steps = max(4, int(dur * self.rate_hz))
        traj = interpolate_segment(self.current_q, target_deg, steps, method='cubic')
        dt = dur / steps
        for row in traj:
            self.send(row)
            time.sleep(dt)

    def pause(self, seconds: float) -> None:
        time.sleep(seconds * (0.08 if self.quick else 1.0))

    def publish_marker(self, pts, kit_z_offset: float = 0.070) -> None:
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
        marker.color.g = 0.8
        marker.color.b = 0.95
        marker.color.a = 1.0
        for x, y, z in pts:
            marker.points.append(Point(x=float(x), y=float(y), z=float(z + kit_z_offset)))
        self.marker_pub.publish(marker)

    def clear_marker(self) -> None:
        marker = Marker()
        marker.header.frame_id = 'base_link'
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = 'tcp_traj'
        marker.id = 0
        marker.action = Marker.DELETE
        self.marker_pub.publish(marker)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--quick', action='store_true', help='Modo acelerado de prueba')
    args, _ = parser.parse_known_args()

    rclpy.init()
    node = Video1Showcase(quick=args.quick)
    try:
        node.clear_marker()
        node.send([0.0, 0.0, 0.0, 0.0, 0.0])
        node.pause(1.0)

        print('\n======================================================')
        print(' [1/5] ACTIVIDAD 4 — Movimiento Individual (5 juntas)')
        print('======================================================')
        act4_targets = {
            'waist': [45.0, -45.0, 80.0],
            'shoulder': [-25.0, 35.0, -15.0],
            'elbow': [40.0, -35.0, 60.0],
            'wrist': [45.0, -45.0, 70.0],
            'gripper': [40.0, -40.0, 25.0],
        }
        for idx, j in enumerate(JOINT_NAMES):
            print(f'  -> Probando {JOINT_LABELS[j]} ({j})')
            for val in act4_targets[j]:
                target = [0.0, 0.0, 0.0, 0.0, 0.0]
                target[idx] = val
                node.move_smooth(target, 0.85)
                node.pause(0.2)
            node.move_smooth([0.0, 0.0, 0.0, 0.0, 0.0], 0.7)

        print('\n======================================================')
        print(' [2/5] ACTIVIDAD 7 — Movimiento Simultaneo (5 configs)')
        print('======================================================')
        for cfg in ACT7_CONFIGS:
            print(f'  -> {cfg["name"]}: {cfg["deg"]}')
            node.move_smooth(cfg['deg'], 1.3)
            node.pause(0.8)
        node.move_smooth([0.0, 0.0, 0.0, 0.0, 0.0], 1.1)

        print('\n======================================================')
        print(' [3/5] ACTIVIDAD 8 — Movimiento Secuencial (Config 4)')
        print('======================================================')
        seq_target = [85.0, -20.0, 55.0, 25.0, 25.0]
        cur = [0.0, 0.0, 0.0, 0.0, 0.0]
        for idx, j in enumerate(JOINT_NAMES):
            cur[idx] = seq_target[idx]
            print(f'  -> Paso {idx + 1}: {JOINT_LABELS[j]} = {seq_target[idx]:+.1f} deg')
            node.move_smooth(list(cur), 0.9)
            node.pause(0.3)
        node.move_smooth([0.0, 0.0, 0.0, 0.0, 0.0], 1.1)

        print('\n======================================================')
        print(' [4/5] ACTIVIDAD 13 — Teach & Repeat (8 poses YAML)')
        print('======================================================')
        poses_file = LAB5_ROOT / 'poses' / 'teach_repeat_poses.yaml'
        poses = yaml.safe_load(poses_file.read_text(encoding='utf-8')) or []
        for pose in poses:
            pos = pose.get('positions', {})
            q = [float(pos.get(j, 0.0)) for j in JOINT_NAMES]
            print(f'  -> Pose "{pose.get("name", "")}": {q}')
            node.move_smooth(q, 1.1)
            node.pause(0.45)

        print('\n======================================================')
        print(' [5/5] ACTIVIDAD 14 — Trazado Virtual en RViz2 (IK)')
        print('======================================================')
        for shape in ('triangle', 'square', 'circle', 'initials'):
            desired, joint_seq, fk_pts = solve_tracing_trajectory(shape, size=0.06)
            print(f'  -> Trazando "{shape}" ({len(joint_seq)} puntos)')
            if fk_pts:
                node.publish_marker(fk_pts)
            if joint_seq:
                node.move_smooth(joint_seq[0], 0.9)
                dt_pt = 0.005 if args.quick else 0.035
                step = 5 if args.quick else 1
                for q in joint_seq[::step]:
                    node.send(q)
                    time.sleep(dt_pt)
            node.pause(0.7)
        node.move_smooth([0.0, 0.0, 0.0, 0.0, 0.0], 1.0)
        print('\n[OK] Secuencia completa de Video 1 finalizada en HOME.')
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
PY
        ;;
    video2)
        _load_ros_env
        YAML_PATH="$LAB5_DIR/choreography/coreografia_chipi_chipi.yaml"
        echo "[INFO] Validando coreografia antes de iniciar..."
        ros2 run lab05_code choreography --yaml "$YAML_PATH" --validate-only
        echo ""
        echo "[GRABACION] Inicia la grabacion de pantalla ahora:"
        for s in 3 2 1; do
            echo "  Iniciando en $s..."
            sleep 1
        done
        exec ros2 run lab05_code choreography --yaml "$YAML_PATH" "$@"
        ;;
    help|-h|--help)
        _print_help
        ;;
    *)
        echo "[ERROR] Subcomando desconocido: $CMD"
        _print_help
        exit 1
        ;;
esac
