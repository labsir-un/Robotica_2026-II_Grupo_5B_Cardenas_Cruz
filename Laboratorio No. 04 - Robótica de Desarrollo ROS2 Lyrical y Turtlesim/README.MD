# Laboratorio 4 — Robótica de Desarrollo: Introducción a ROS 2 Lyrical Luth y Turtlesim
### ROS 2 Lyrical Luth · Ubuntu 26.04 LTS · Turtlesim · Python (`rclpy`)

<div align="center">

[![Ubuntu 26.04 LTS](https://img.shields.io/badge/Ubuntu-26.04%20LTS-E95420?logo=ubuntu&logoColor=white)](#)
[![ROS 2 Lyrical](https://img.shields.io/badge/ROS%202-Lyrical%20Luth-22314E?logo=ros&logoColor=white)](#)
[![Turtlesim](https://img.shields.io/badge/Simulador-Turtlesim-2ea44f)](#)
[![Python](https://img.shields.io/badge/Lenguaje-Python%20(rclpy)-3776AB?logo=python&logoColor=white)](#)
[![RMW](https://img.shields.io/badge/RMW-CycloneDDS-007ACC)](#)

**Universidad Nacional de Colombia — Sede Bogotá**  
**Facultad de Ingeniería · Departamento de Ingeniería Mecánica y Mecatrónica · LabSIR**  
**Asignatura:** Robótica (2026-II)  
**Grupo 5B:** Ariel Giovanni Cárdenas Santisteban

</div>

---

## Índice
1. [Descripción general y objetivos](#1-descripción-general-y-objetivos)
2. [Entorno de desarrollo, configuración y compilación](#2-entorno-de-desarrollo-configuración-y-compilación)
3. [Control manual de la tortuga](#3-control-manual-de-la-tortuga)
4. [Funciones complementarias y trayectorias automáticas](#4-funciones-complementarias-y-trayectorias-automáticas)
5. [Dibujo automático de letras personalizadas](#5-dibujo-automático-de-letras-personalizadas)
6. [Sistema líder-seguidor con dos tortugas](#6-sistema-líder-seguidor-con-dos-tortugas)
7. [Diagrama de flujo del sistema](#7-diagrama-de-flujo-del-sistema)
8. [Arquitectura de comunicación ROS 2 e inspección](#8-arquitectura-de-comunicación-ros-2-e-inspección)
9. [Evidencias, presentación y videos demostrativos](#9-evidencias-presentación-y-videos-demostrativos)
10. [Conclusiones y aprendizajes](#10-conclusiones-y-aprendizajes)
11. [Referencias](#11-referencias)

---

## 1. Descripción general y objetivos

En esta práctica se introduce el ecosistema de **ROS 2 Lyrical Luth** sobre **Ubuntu 26.04 LTS**, empleando el simulador **Turtlesim** para diseñar, implementar y verificar nodos propios en Python (`rclpy`) sin utilizar `turtle_teleop_key`.

La solución desarrollada en el paquete `my_turtle_controller` integra:
- **Control manual por teclado** de `turtle1` mediante lectura no bloqueante de la terminal.
- **Acciones complementarias y trayectorias automáticas** (cuadrado, triángulo equilátero, reinicio, control de lápiz, trayectoria autónoma con evasión de bordes y detención inmediata) gestionadas por una máquina de estados a 50 Hz que no bloquea el ejecutor de ROS 2.
- **Dibujo automático de letras personalizadas** correspondientes a las iniciales del integrante del Grupo 5B (`A, G, C, S`), modularizadas en un archivo independiente (`letters.py`).
- **Sistema líder-seguidor** con un segundo nodo propio (`turtle_follower.py`) que crea a `turtle2` mediante el servicio `/spawn` y controla su velocidad de manera proporcional para seguir continuamente a `turtle1`.

### Resultados de aprendizaje
- Comprender y aplicar los conceptos fundamentales de ROS 2: nodos, tópicos, servicios y herramientas de inspección.
- Utilizar comandos esenciales de Linux en Ubuntu 26.04 LTS y la compilación de workspaces con `colcon`.
- Implementar nodos propios en Python (`rclpy`) utilizando publicación, suscripción y llamadas asíncronas a servicios (`geometry_msgs`, `turtlesim_msgs`, `std_srvs`).
- Analizar y documentar la arquitectura de comunicación del sistema mediante CLI de ROS 2 y `rqt_graph`.

---

## 2. Entorno de desarrollo, configuración y compilación

### Especificaciones del entorno
- **Sistema operativo:** Ubuntu 26.04.1 LTS (*Resolute Raccoon*) sobre WSL2 con soporte gráfico activo (`DISPLAY=:0`, `WAYLAND_DISPLAY=wayland-0`).
- **Distribución ROS 2:** ROS 2 Lyrical Luth (`ROS_DISTRO=lyrical`).
- **Interfaces de Turtlesim:** En ROS 2 Lyrical las interfaces `Pose`, `Spawn`, `SetPen` y `TeleportAbsolute` pertenecen al paquete **`turtlesim_msgs`** (en lugar de `turtlesim`).
- **Lenguaje y middleware:** Python 3.14 (`rclpy`) con **Eclipse CycloneDDS** (`rmw_cyclonedds_cpp`).

> **Nota técnica (resolución de descubrimiento DDS en WSL2):** Con `networkingMode=Mirrored` en WSL2, el middleware por defecto (`rmw_fastrtps_cpp`) presentó fallas de descubrimiento local debido a que la interfaz `lo` carece del flag `MULTICAST`. La instalación y selección de `ros-lyrical-rmw-cyclonedds-cpp` (`export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp` en `~/.bashrc`) resolvió de forma estable y permanente la comunicación entre nodos.

### Estructura del directorio del laboratorio y paquete `my_turtle_controller`

```text
Laboratorio No. 04 - Robótica de Desarrollo ROS2 Lyrical y Turtlesim/
├── README.MD                            # Informe técnico y documentación de la práctica
├── Resultados/                          # Evidencias gráficas de simulación, CLI y rqt_graph
│   ├── control_manual.png
│   ├── cuadrado.png
│   ├── triangulo.png
│   ├── trayectoria_auto.png
│   ├── letras_personalizadas.png
│   ├── lider_seguidor.png
│   ├── inspeccion_cli.png
│   └── rqt_graph.png
└── my_turtle_controller/
    ├── package.xml                      # Dependencias: rclpy, geometry_msgs, turtlesim_msgs, std_srvs
    ├── setup.py                         # Entry points: move_turtle y turtle_follower
    ├── setup.cfg
    ├── resource/
    │   └── my_turtle_controller
    └── my_turtle_controller/
        ├── __init__.py
        ├── letters.py                   # Trazos normalizados de las iniciales del Grupo 5B (A, G, C, S)
        ├── move_turtle.py               # Nodo principal /turtle_controller (teclado, figuras, letras y servicios)
        └── turtle_follower.py           # Nodo líder-seguidor /turtle_follower (/spawn + control proporcional)
```

### Compilación y ejecución

1. **Compilar el workspace:**
   ```bash
   cd ~/colcon_ws
   source /opt/ros/lyrical/setup.bash
   export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
   colcon build --symlink-install --packages-select my_turtle_controller
   source install/setup.bash
   ```
2. **Terminal 1 — Simulador Turtlesim:**
   ```bash
   ros2 run turtlesim turtlesim_node
   ```
3. **Terminal 2 — Controlador interactivo de `turtle1`:**
   ```bash
   ros2 run my_turtle_controller move_turtle
   ```
4. **Terminal 3 — Nodo líder-seguidor (`turtle2`):**
   ```bash
   ros2 run my_turtle_controller turtle_follower
   ```

---

## 3. Control manual de la tortuga

El nodo `/turtle_controller` (`move_turtle.py`) reemplaza completamente a `turtle_teleop_key`:

- **Lectura no bloqueante sin buffer:** Se configura la entrada estándar en modo `cbreak` (`termios` + `tty.setcbreak`) y se consulta en cada ciclo del temporizador principal de 50 Hz mediante `select.select(..., timeout=0)` junto con `os.read(fd, 1)` directo sobre el descriptor de archivo, evitando que el buffer interno de Python divida las secuencias ANSI de 3 bytes de las flechas (`\x1b[A`, `\x1b[B`, `\x1b[C`, `\x1b[D`).
- **Mapeo de velocidades en `/turtle1/cmd_vel` (`geometry_msgs/msg/Twist`):**
  - `↑` / `↓`: velocidad lineal `linear.x = ±2.0 u/s` durante pulsos seguros de `0.25 s`.
  - `←` / `→`: velocidad angular `angular.z = ±2.0 rad/s` durante pulsos seguros de `0.25 s`.
- **Prioridad manual:** Al presionar cualquier flecha durante una trayectoria automática o dibujo de letra, se cancela de inmediato la secuencia activa y el operador retoma el control directo.
- **Finalización segura:** Con `x` o `Ctrl+C` se detienen las tortugas (`Twist(0, 0)`), se restaura la configuración original de la terminal en `finally` y se maneja limpiamente `ExternalShutdownException` de ROS 2 Lyrical.

<div align="center">
  <img src="./Resultados/control_manual.png" alt="Control manual de Turtlesim" width="460"><br>
  <em>Figura 1. Control manual por teclado y alternancia de lápiz (<code>↑, ↓, ←, →, p</code>) sobre <code>turtle1</code>.</em>
</div>

---

## 4. Funciones complementarias y trayectorias automáticas

Gestionadas mediante una máquina de estados (`IDLE`, `MANUAL`, `TIMED_SEQ`, `WAYPOINTS`, `AUTO_BOUNCE`) ejecutada en el temporizador a **50 Hz**:

| Tecla | Acción | Implementación técnica |
| :---: | :--- | :--- |
| **`s`** | Cuadrado | Encola 4 avances (`2.0 u/s`, `1.0 s`) y 4 giros de $90^\circ$ ($\pi/2\text{ rad/s}$, `1.0 s`). |
| **`t`** | Triángulo equilátero | Encola 3 avances (`2.0 u/s`, `1.1 s`) y 3 giros exteriores de $120^\circ$ ($2\pi/3\text{ rad/s}$, `1.0 s`). |
| **`r`** | Reiniciar `turtle1` y limpiar | Levanta el lápiz, llama `/turtle1/teleport_absolute` hacia el centro `(5.54, 5.54, 0.0)` y limpia con `/clear` (sin borrar `turtle2`). |
| **`p`** | Alternar lápiz | Invoca `/turtle1/set_pen` cambiando `off` entre `0` (trazo activo) y `1` (levantado). |
| **`a`** | Trayectoria automática | Avanza monitoreando `/turtle1/pose`; al detectar cercanía a los bordes `[1.2, 9.8]`, gira automáticamente hacia el centro sin colisionar. |
| **`q`** | Parada inmediata | Vacía las colas activas, regresa a `IDLE` y publica `Twist(0, 0)` en `/turtle1/cmd_vel`. |

<div align="center">
  <table>
    <tr>
      <td align="center"><img src="./Resultados/cuadrado.png" alt="Cuadrado automático" width="280"><br><em>Figura 2a. Cuadrado (<code>s</code>).</em></td>
      <td align="center"><img src="./Resultados/triangulo.png" alt="Triángulo equilátero automático" width="280"><br><em>Figura 2b. Triángulo equilátero (<code>t</code>).</em></td>
      <td align="center"><img src="./Resultados/trayectoria_auto.png" alt="Trayectoria automática con evasión de bordes" width="280"><br><em>Figura 2c. Evasión de bordes (<code>a</code>).</em></td>
    </tr>
  </table>
</div>

---

## 5. Dibujo automático de letras personalizadas

A partir del nombre completo del integrante del **Grupo 5B**:
- **A**riel **G**iovanni **C**árdenas **S**antisteban → `A, G, C, S`

### Decisión de diseño para evitar colisiones de teclas
Debido a que las letras **`A`** y **`S`** coinciden con las teclas asignadas a *trayectoria automática* y *cuadrado*, se definió una convención clara y consistente en `move_turtle.py`:
- **Minúsculas (`s`, `t`, `r`, `p`, `a`, `q`):** acciones complementarias y figuras geométricas.
- **MAYÚSCULAS (`A`, `G`, `C`, `S`):** dibujo automático de las iniciales del integrante.

### Implementación modular (`letters.py`)
Cada letra se define en `letters.py` como una lista de trazos en coordenadas normalizadas $(u, v) \in [0, 1]^2$, escalados a un tamaño de $1.6 \times 2.4$ unidades y acotados automáticamente dentro de los límites seguros del lienzo. Para letras con trazos desconectados (como `A`), la cola de waypoints levanta el lápiz vía `/turtle1/set_pen`, desplaza la tortuga en lazo cerrado usando `/turtle1/pose` hasta el inicio del siguiente trazo y vuelve a bajar el lápiz.

| Tecla | Letra | Correspondencia | Trazos |
| :---: | :---: | :--- | :---: |
| `A` | **A** | **A**riel Giovanni Cárdenas Santisteban | 2 trazos (pirámide + barra central) |
| `G` | **G** | Ariel **G**iovanni Cárdenas Santisteban | 1 trazo continuo con barra interna |
| `C` | **C** | Ariel Giovanni **C**árdenas Santisteban | 1 trazo continuo abierto a la derecha |
| `S` | **S** | Ariel Giovanni Cárdenas **S**antisteban | 1 trazo continuo en doble curva |

<div align="center">
  <img src="./Resultados/letras_personalizadas.png" alt="Iniciales del Grupo 5B dibujadas en Turtlesim" width="460"><br>
  <em>Figura 3. Trazado automático de las iniciales en Turtlesim.</em>
</div>

---

## 6. Sistema líder-seguidor con dos tortugas

El comportamiento líder-seguidor se implementó en el nodo independiente `turtle_follower.py` (`/turtle_follower`):

1. **Creación de `turtle2`:** Al iniciar, invoca el servicio `/spawn` (`turtlesim_msgs/srv/Spawn`) en la posición `(2.0, 2.0, 0.0)` con nombre `turtle2` y configura un lápiz amarillo mediante `/turtle2/set_pen` para distinguir su recorrido del de `turtle1`.
2. **Lectura de poses:** Se suscribe simultáneamente a `/turtle1/pose` (líder) y `/turtle2/pose` (seguidor).
3. **Ley de control proporcional (20 Hz):**
   $$\Delta x = x_1 - x_2, \qquad \Delta y = y_1 - y_2, \qquad d = \sqrt{\Delta x^2 + \Delta y^2}$$
   $$\theta_{\text{des}} = \operatorname{atan2}(\Delta y, \Delta x), \qquad e_\theta = \operatorname{atan2}\big(\sin(\theta_{\text{des}} - \theta_2),\ \cos(\theta_{\text{des}} - \theta_2)\big)$$
   Cuando $d > 0.6$ unidades, publica en `/turtle2/cmd_vel`:
   $$v = \min\!\big(v_{\max},\ K_v \, d \, \max(0, \cos e_\theta)\big), \qquad \omega = \operatorname{clip}\!\big(K_\omega \, e_\theta,\ -\omega_{\max},\ \omega_{\max}\big)$$

<div align="center">
  <img src="./Resultados/lider_seguidor.png" alt="Sistema líder-seguidor en Turtlesim" width="460"><br>
  <em>Figura 4. Sistema líder-seguidor: <code>turtle1</code> (trazo blanco) y <code>turtle2</code> (trazo amarillo).</em>
</div>

---

## 7. Diagrama de flujo del sistema

```mermaid
flowchart TD
    A(["Inicio de nodos ROS 2\n(turtlesim, turtle_controller, turtle_follower)"]) --> B["Inicializar publicadores, suscriptores\ny clientes de servicios (/spawn, /set_pen, /clear)"]
    B --> C["Llamar /spawn para crear turtle2"]
    C --> D["Bucle principal no bloqueante\n(50 Hz en move_turtle / 20 Hz en turtle_follower)"]

    D --> E{"Lectura no bloqueante\ndel teclado"}
    E -- "Flechas ↑ ↓ ← →" --> F["Control manual:\nTwist lineal o angular (0.25 s)"]
    E -- "s / t / a" --> G["Trayectoria automática:\ncuadrado, triángulo o evasión de bordes"]
    E -- "A, G, C, S" --> H["Dibujo de letra personalizada:\ncola de waypoints + /turtle1/set_pen"]
    E -- "p / r" --> I["Servicios de turtlesim:\nalternar lápiz o reiniciar turtle1"]
    E -- "q" --> J["Detención inmediata:\nvaciar colas y Twist(0, 0)"]
    E -- "x o Ctrl+C" --> Z(["Finalización segura:\ndetener tortugas, restaurar terminal\ny cerrar rclpy"])

    F --> K["Publicar velocidad en /turtle1/cmd_vel"]
    G --> K
    H --> K
    I --> D
    J --> K

    K --> L["turtlesim actualiza simulación y publica\n/turtle1/pose y /turtle2/pose"]
    L --> M["turtle_follower lee /turtle1/pose y /turtle2/pose"]
    M --> N["Calcular distancia d y error angular e_theta"]
    N --> O{"¿d > 0.6?"}
    O -- "Sí" --> P["Calcular control proporcional (v, w)\ny publicar en /turtle2/cmd_vel"]
    O -- "No" --> Q["Publicar Twist(0, 0) en /turtle2/cmd_vel"]
    P --> D
    Q --> D
```

---

## 8. Arquitectura de comunicación ROS 2 e inspección

### Resumen de nodos, tópicos y servicios

| Elemento | Nombre | Tipo / Rol |
| :--- | :--- | :--- |
| **Nodo** | `/turtlesim` | Simulador 2D; consume `cmd_vel`, publica `pose` y expone servicios |
| **Nodo** | `/turtle_controller` | Control manual por teclado, figuras, letras y servicios de `turtle1` |
| **Nodo** | `/turtle_follower` | Spawnea `turtle2` y ejecuta control líder-seguidor hacia `turtle1` |
| **Tópico** | `/turtle1/cmd_vel` | `geometry_msgs/msg/Twist` — `/turtle_controller` → `/turtlesim` |
| **Tópico** | `/turtle2/cmd_vel` | `geometry_msgs/msg/Twist` — `/turtle_follower` → `/turtlesim` |
| **Tópico** | `/turtle1/pose`, `/turtle2/pose` | `turtlesim_msgs/msg/Pose` — `/turtlesim` → controladores |
| **Servicio** | `/spawn` | `turtlesim_msgs/srv/Spawn` — creación de `turtle2` |
| **Servicio** | `/turtle1/set_pen`, `/turtle2/set_pen` | `turtlesim_msgs/srv/SetPen` — control de trazo y color del lápiz |
| **Servicio** | `/turtle1/teleport_absolute`, `/clear` | `turtlesim_msgs/srv/TeleportAbsolute`, `std_srvs/srv/Empty` — reinicio y limpieza |

### Salidas de inspección en consola

1. **`ros2 node list`:** `/turtle_controller`, `/turtle_follower`, `/turtlesim` (sin `turtle_teleop_key`).
2. **`ros2 topic list`:** `/turtle1/cmd_vel`, `/turtle1/pose`, `/turtle2/cmd_vel`, `/turtle2/pose`, `/rosout`, `/parameter_events`.
3. **`ros2 topic info /turtle1/cmd_vel`:** `Type: geometry_msgs/msg/Twist`, `Publisher count: 1`, `Subscription count: 1`.
4. **`ros2 topic echo /turtle1/pose`** y **`ros2 service list`**: validación de poses en tiempo real y servicios `/spawn`, `/clear`, `/turtle1/set_pen`, `/turtle1/teleport_absolute`, `/turtle2/set_pen`.

<div align="center">
  <img src="./Resultados/inspeccion_cli.png" alt="Salida de comandos de inspección ROS 2" width="760"><br>
  <em>Figura 5. Captura en consola de la inspección CLI sobre los 3 nodos activos.</em>
</div>

#### `rqt_graph`
<div align="center">
  <img src="./Resultados/rqt_graph.png" alt="Grafo de comunicación en rqt_graph" width="820"><br>
  <em>Figura 6. Arquitectura ROS 2 visualizada en <code>rqt_graph</code> (<code>/turtle_controller</code>, <code>/turtle_follower</code> y <code>/turtlesim</code>).</em>
</div>

---

## 9. Evidencias, presentación y videos demostrativos

- **Presentación en Canva (10 diapositivas con notas del presentador):** [Ver presentación en Canva](https://www.canva.com/d/SrwB4iKSBTR25tX)

### 9.1 Evidencias gráficas

Todas las capturas de simulación, inspección CLI y `rqt_graph` fueron generadas en **ROS 2 Lyrical Luth** y almacenadas en `./Resultados/`:

- [x] `./Resultados/control_manual.png` — Movimiento manual con flechas (`↑, ↓, ←, →`) y control de lápiz (`p`).
- [x] `./Resultados/cuadrado.png` — Dibujo automático de cuadrado (`s`).
- [x] `./Resultados/triangulo.png` — Dibujo automático de triángulo equilátero (`t`).
- [x] `./Resultados/trayectoria_auto.png` — Trayectoria automática con evasión de límites (`a`).
- [x] `./Resultados/letras_personalizadas.png` — Iniciales del Grupo 5B (`A, G, C, S`).
- [x] `./Resultados/lider_seguidor.png` — Sistema líder-seguidor (`turtle1` en blanco y `turtle2` en amarillo).
- [x] `./Resultados/inspeccion_cli.png` — Salida de consola de los comandos `ros2`.
- [x] `./Resultados/rqt_graph.png` — Grafo de nodos y tópicos en `rqt_graph`.

### 9.1 Videos demostrativos (Intro oficial LabSIR)
*(Los archivos `.mp4` grabados se enlazan desde YouTube/Drive debido al límite de tamaño de archivo en GitHub).*

<!-- Reemplazar VIDEO_ID_LAB4_PRES y VIDEO_ID_LAB4_DEMO con los enlaces finales de YouTube/Drive y descomentar:
- **Video 1 — Presentación técnica (10 diapositivas):** https://www.youtube.com/watch?v=VIDEO_ID_LAB4_PRES
- **Video 2 — Demostración en vivo sobre Turtlesim + `rqt_graph`:** https://www.youtube.com/watch?v=VIDEO_ID_LAB4_DEMO
-->

### 9.2 Video explicativo

- **Estado:** *pendiente enlazar URL de YouTube/Drive tras subir el video.* <!-- PEGAR AQUÍ EL ENLACE DE YOUTUBE -->

Incluye:
- Entorno en **ROS 2 Lyrical Luth** y decisiones técnicas (`turtlesim_msgs`, CycloneDDS y máquina de estados a 50 Hz).
- Demostración en vivo del control manual por teclado (sin `turtle_teleop_key`), figuras (`s`, `t`), evasión de bordes (`a`), letras personalizadas (`A, G, C, S`) y esquema líder-seguidor (`turtle1` / `turtle2`).
- Inspección de la arquitectura ROS 2 mediante CLI (`ros2 node/topic/service`) y `rqt_graph`.

---

## 10. Conclusiones y aprendizajes

- La arquitectura desacoplada de **ROS 2** (nodos independientes comunicados por tópicos y servicios) permitió separar limpiamente el control interactivo de `turtle1` (`/turtle_controller`) del algoritmo líder-seguidor de `turtle2` (`/turtle_follower`) sin interferencias mutuas.
- Implementar las trayectorias automáticas y el dibujo de letras mediante una **máquina de estados no bloqueante** dentro de un temporizador de `rclpy` (en lugar de pausas bloqueantes con `time.sleep`) garantiza que el nodo responda de forma instantánea a `q` (detención) o a comandos manuales en cualquier momento.
- En **ROS 2 Lyrical Luth** es fundamental considerar los cambios de paquetes y APIs respecto a versiones anteriores (uso de `turtlesim_msgs` en lugar de `turtlesim`, `logger.warning()` en lugar de `logger.warn()`, y manejo de `ExternalShutdownException` en el cierre).
- En entornos **WSL2 con red `Mirrored`**, configurar el RMW a **Eclipse CycloneDDS** (`rmw_cyclonedds_cpp`) eliminó los problemas de descubrimiento multicast de FastDDS y aseguró una comunicación confiable entre todos los nodos.

---

## 11. Referencias

1. LabSIR UN. *Intro Linux - Ubuntu 22.04*. Disponible en: https://github.com/labsir-un/ROB_Intro_Linux
2. LabSIR UN. *Intro ROS 2 Lyrical Luth*. Disponible en: https://github.com/labsir-un/Robotica_2026-II_Instalacion_ROS2_Lyrical_Ubuntu_26.04
3. LabSIR UN. *Intro Turtlesim con ROS 2 Lyrical Luth*. Disponible en: https://github.com/labsir-un/Robotica_2026-II_Turtlesim_ROS2_Lyrical
4. LabSIR UN. *Arquitectura de funcionamiento de ROS 2 Lyrical Luth*. Disponible en: https://github.com/labsir-un/Robotica_2026-II_Arquitectura_Funcionamiento_ROS2_Graph
5. Open Robotics. *ROS 2 Lyrical Luth Documentation — Using turtlesim, ros2, and rqt*. Disponible en: https://docs.ros.org/en/lyrical/Tutorials/Beginner-CLI-Tools/Introducing-Turtlesim/Introducing-Turtlesim.html
