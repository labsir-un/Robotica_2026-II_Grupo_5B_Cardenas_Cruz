# Laboratorio 5 — Cinemática, Trayectorias y Coreografía con Phantom X Pincher X100
### ROS 2 Lyrical Luth · Ubuntu 26.04 LTS · RViz2 · Python (`rclpy`) · Estudio Web & CLI

<div align="center">

[![Ubuntu 26.04 LTS](https://img.shields.io/badge/Ubuntu-26.04%20LTS-E95420?logo=ubuntu&logoColor=white)](#)
[![ROS 2 Lyrical](https://img.shields.io/badge/ROS%202-Lyrical%20Luth-22314E?logo=ros&logoColor=white)](#)
[![Python](https://img.shields.io/badge/Lenguaje-Python%203.14%20(rclpy)-3776AB?logo=python&logoColor=white)](#)
[![RMW](https://img.shields.io/badge/RMW-CycloneDDS-007ACC)](#)
[![DYNAMIXEL](https://img.shields.io/badge/DYNAMIXEL-AX--12A%20%7C%20XL430-00979D)](#)

**Universidad Nacional de Colombia — Sede Bogotá**  
**Facultad de Ingeniería · Departamento de Ingeniería Mecánica y Mecatrónica · LabSIR**  
**Asignatura:** Robótica (2026-II)  
**Grupo 5B:** Ariel Giovanni Cárdenas Santisteban

</div>

---

## Índice
1. [Descripción general y arquitectura](#1-descripción-general-y-arquitectura)
2. [Requisitos del entorno, compilación y lanzadores](#2-requisitos-del-entorno-compilación-y-lanzadores)
3. [Identificación, dimensiones y límites seguros (Actividades 1–6)](#3-identificación-dimensiones-y-límites-seguros-actividades-16)
4. [Movimiento multiarticular, interpolación y sinusoidal (Actividades 7–10)](#4-movimiento-multiarticular-interpolación-y-sinusoidal-actividades-710)
5. [Cinemática directa (DH) e inversa analítica (Actividades 11–12)](#5-cinemática-directa-dh-e-inversa-analítica-actividades-1112)
6. [Enseñanza de poses YAML y trazado de figuras (Actividades 13–14)](#6-enseñanza-de-poses-yaml-y-trazado-de-figuras-actividades-1314)
7. [Coreografía musical robótica por FFT y patrones rítmicos (Actividad 15)](#7-coreografía-musical-robótica-por-fft-y-patrones-rítmicos-actividad-15)
8. [Plano de planta y diagramas](#8-plano-de-planta-y-diagramas)
9. [Presentación, evidencias y videos demostrativos](#9-presentación-evidencias-y-videos-demostrativos)
10. [Aprendizajes, dificultades y conclusiones](#10-aprendizajes-dificultades-y-conclusiones)
11. [Referencias](#11-referencias)

---

## 1. Descripción general y arquitectura

Este desarrollo implementa y verifica en simulación las **15 actividades** de la guía del **Laboratorio No. 05** para el manipulador serial **Phantom X Pincher X100** exclusivamente sobre **Ubuntu 26.04 LTS** y **ROS 2 Lyrical Luth**, estructurado en tres paquetes `ament_python`:

| Paquete / Carpeta | Responsabilidad |
| :--- | :--- |
| **`pincher_description/`** | Modelos URDF/Xacro duales (`robot_variant:=bioloid` del KIT LabSIR y `robot_variant:=px100`), 34 mallas STL/DAE, `rviz/pincher.rviz` y launches de visualización. |
| **`pincher_control/`** | Nodo `pincher_controller` (`control_servo`) compatible con **AX-12A** (Protocolo 1.0) y **XL430** (Protocolo 2.0) mediante perfiles YAML, cierre simulado en `/joint_states` a `30 Hz` (`use_hardware:=false`), `scan_dynamixel` y `pincher_gui`. |
| **`lab05_code/`** | Motor cinemático (`kinematics.py`), nodos CLI (`measure_stl`, `calibration`, `interpolation`, `sinusoidal`, `fk_dh`, `ik`, `tracing`, `choreography`, `choreography_cli`) y **Web Studio** (`web_studio`, puerto `5050`). |
| **`choreography/` & `poses/`** | Archivos YAML de coreografías (`coreografia_chipi_chipi.yaml`, `coreografia_pedro.yaml`), audio (`audio/CancionRob_tica.mp3`) y 8 poses *Teach & Repeat* (`teach_repeat_poses.yaml`). |
| **`results/` & `Plano_Lab5/`** | Gráficas experimentales de simulación, `safe_limits.yaml`, plano de planta y diagrama DH. |
| **`presentacion/` & `grabar_demos_sim.sh`** | Presentación HTML5, guion de exposición y script automático para lanzar RViz2 y demostrar todas las actividades. |

```mermaid
flowchart TD
    UI["Web Studio (http://localhost:5050)\nAct 4..15 + Disenador de Coreografia"] <--> WS["lab05_web_studio\n(lab05_code)"]
    CLI["Nodos CLI (calibration, interpolation,\nsinusoidal, tracing, choreography, choreography_cli)"] --> CMD["/pincher/command\n(sensor_msgs/JointState)"]
    WS --> CMD
    WS --> SRV["/pincher/home · /pincher/torque_enable\n/pincher/software_stop"]
    WS --> MRK["/tcp_trajectory (visualization_msgs/Marker)"]
    CMD --> CTRL["pincher_controller\n(pincher_control)"]
    SRV --> CTRL
    CTRL --> JS["/joint_states\n(sensor_msgs/JointState)"]
    JS --> RSP["robot_state_publisher"]
    RSP --> RVIZ["RViz2 (RobotModel + TF + Marker)"]
    JS --> WS
```

---

## 2. Requisitos del entorno, compilación y lanzadores

### 2.1. Compilación limpia en workspace ROS 2 Lyrical Luth
*(La carpeta del repositorio no incluye `build/`, `install/` ni `log/`)*.

```bash
cd ~/colcon_ws
source /opt/ros/lyrical/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
colcon build --symlink-install --packages-select pincher_description pincher_control lab05_code
source install/setup.bash
```

> **Nota técnica (WSLg + RViz2):** En WSL2 con WSLg (`WAYLAND_DISPLAY=wayland-0` y `DISPLAY=:0`), Qt intenta crear la ventana por Wayland mientras OGRE usa GLX (X11), generando `Invalid parentWindowHandle`. Los launches fijan `QT_QPA_PLATFORM=xcb` automáticamente para `rviz2`.

### 2.2. Modos de lanzamiento
- **Simulación completa (RViz2 + controlador + Web Studio puerto `5050`):**
  ```bash
  ros2 launch lab05_code lab05_full.launch.py
  ```
- **Simulación solo terminal + RViz2 (sin servidor HTML):**
  ```bash
  ros2 launch lab05_code lab05_cli.launch.py
  ```
- **Variante PX100 o sin plataforma KIT:**
  ```bash
  ros2 launch lab05_code lab05_full.launch.py robot_variant:=px100
  ros2 launch lab05_code lab05_full.launch.py show_kit:=false
  ```
- **Robot físico (`use_hardware:=true`, requiere `ros-lyrical-dynamixel-sdk`):**
  ```bash
  ros2 run pincher_control scan_dynamixel --ros-args -p port:=/dev/ttyUSB0 -p protocol_version:=1.0
  ros2 launch lab05_code lab05_full.launch.py use_hardware:=true motor_model:=ax12a port:=/dev/ttyUSB0
  ```

---

## 3. Identificación, dimensiones y límites seguros (Actividades 1–6)

### 3.1. Tabla de articulaciones e IDs DYNAMIXEL (Actividad 2)
| Articulación | ID | Referencia (HOME = 0°) | Sentido positivo (`joint_signs`) | Función |
| :--- | :---: | :--- | :--- | :--- |
| Base (`waist`) | 1 | Brazo centrado hacia +X (raw `512` / `2048`) | Giro antihorario (`+Z` hacia `+Y`) | Rotación de base |
| Hombro (`shoulder`) | 2 | Brazo extendido vertical hacia arriba (`+Z`) | Inclinación hacia `+X` | Elevación del brazo |
| Codo (`elbow`) | 3 | Antebrazo alineado con el brazo | Flexión hacia adelante | Posición radial/vertical |
| Muñeca (`wrist`) | 4 | Efector alineado con el antebrazo | Inclinación hacia adelante | Orientación del TCP |
| Pinza (`gripper`) | 5 | Posición neutra centrada | Apertura/cierre de falanges | Efector final |

### 3.2. Dimensiones geométricas medidas sobre STL (Actividad 3)
Obtenidas mediante `ros2 run lab05_code measure_stl` sobre los modelos STL/DAE del manipulador:
- **Altura base del brazo → eje hombro ($L_1$):** `54.0 mm` (`+70.0 mm` adicionales de plataforma KIT `base_link`)
- **Hombro → codo ($L_2$):** `99.5 mm`
- **Codo → muñeca ($L_3$):** `99.5 mm`
- **Muñeca → TCP ($L_4$):** `83.5 mm`
- **Alcance radial máximo ($L_2 + L_3 + L_4$):** `282.5 mm`
- **Alcance vertical máximo ($L_1 + L_2 + L_3 + L_4$):** `336.5 mm` (desde `arm_base_link`)

<div align="center">
  <img src="./Plano_Lab5/diagrama_dh_dimensiones.png" alt="Diagrama geométrico y marcos DH del Phantom X Pincher X100" width="660"><br>
  <em>Figura 3.1: Diagrama geométrico, longitudes de eslabones y parámetros DH estándar.</em>
</div>

### 3.3. Calibración y límites seguros en simulación (Actividades 4–6)
Al ejecutar `ros2 run lab05_code calibration --motor-model ax12a` sobre el lazo simulado `/joint_states` (cuantización de 10 bits: $300^\circ / 1023 \approx 0.293^\circ$) y verificar `results/safe_limits.yaml`:

| Articulación | Error máx. sim. (`e_q`) | Home Raw | Tope mecánico URDF | Límite seguro (`safe_limits.yaml`) | Margen |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Base (`waist`) | `0.12°` | `512` | `[-150°, +150°]` | `[-145°, +145°]` | `5°` |
| Hombro (`shoulder`) | `0.12°` | `512` | `[-120°, +120°]` | `[-96°, +96°]` | `24°` |
| Codo (`elbow`) | `0.12°` | `512` | `[-139°, +139°]` | `[-135°, +135°]` | `4°` |
| Muñeca (`wrist`) | `0.12°` | `512` | `[-98°, +103°]` | `[-94°, +99°]` | `4°` |
| Pinza (`gripper`) | `0.09°` | `512` | `[-90°, +90°]` | `[-60°, +60°]` | `30°` |

<div align="center">
  <img src="./results/calibration/calibracion_resumen.png" alt="Resumen de calibración en simulación AX-12A" width="620"><br>
  <em>Figura 3.2: Error articular máximo y promedio registrado sobre <code>/joint_states</code> en simulación.</em>
</div>

---

## 4. Movimiento multiarticular, interpolación y sinusoidal (Actividades 7–10)

- **Actividad 7 (Simultáneo):** Se validaron y ejecutaron las 5 configuraciones de la guía (`[0,0,0,0,0]`, `[25,25,20,-20,0]`, `[-35,35,-30,30,0]`, `[85,-20,55,25,0]` y `[80,-35,55,-45,0]`), confirmando cumplimiento del 100% dentro de `safe_limits.yaml`.
- **Actividad 8 (Secuencial vs. Simultáneo):** En modo simultáneo la transición tarda `1×` (~`1.3 s`) describiendo un arco espacial continuo del TCP; en modo secuencial (`Base → Hombro → Codo → Muñeca → Pinza`) tarda `~5×` con una ruta quebrada eje por eje, útil para depuración aislada.
- **Actividad 9 (Interpolación):** `ros2 run lab05_code interpolation` compara interpolación **lineal** (discontinuidades de velocidad en extremos) frente a **cúbica** ($C^1$) y **quíntica** ($C^2$, velocidad y aceleración nulas en inicio y fin).
- **Actividad 10 (Sinusoidal):** `ros2 run lab05_code sinusoidal --execute` evalúa $q(t) = q_0 + A\sin(2\pi f t)$ sobre el hombro publicando a `40 Hz` y midiendo `/joint_states` a `30 Hz`:

| Prueba (`shoulder`) | Error Máximo (`deg`) | RMSE (`deg`) |
| :--- | :---: | :---: |
| `A = 30°, f = 0.25 Hz` | `1.24°` | `0.49°` |
| `A = 30°, f = 0.50 Hz` | `2.38°` | `0.95°` |
| `A = 60°, f = 0.25 Hz` | `2.42°` | `0.92°` |
| `A = 60°, f = 0.50 Hz` | `4.71°` | `1.98°` |

<div align="center">
  <table>
    <tr>
      <td align="center"><img src="./results/interpolation/interpolacion_comparativa.png" alt="Comparación de interpolación" width="420"><br><em>Figura 4.1: Comparativa lineal vs. cúbica vs. quíntica.</em></td>
      <td align="center"><img src="./results/sinusoidal/sinusoidal_resultados.png" alt="Resultados trayectoria sinusoidal" width="440"><br><em>Figura 4.2: Seguimiento sinusoidal a 30 Hz en simulación.</em></td>
    </tr>
  </table>
</div>

---

## 5. Cinemática directa (DH) e inversa analítica (Actividades 11–12)

### 5.1. Parámetros Denavit–Hartenberg estándar (`arm_base_link → TCP`)
| Eslabón $i$ | $\theta_i$ | $d_i$ (mm) | $a_i$ (mm) | $\alpha_i$ |
| :---: | :---: | :---: | :---: | :---: |
| 1 | $q_1$ | `54.0` | `0.0` | `-90°` |
| 2 | $q_2 - 90^\circ$ | `0.0` | `99.5` | `0°` |
| 3 | $q_3$ | `0.0` | `99.5` | `0°` |
| 4 | $q_4$ | `0.0` | `83.5` | `0°` |

Evaluación numérica (`ros2 run lab05_code fk_dh`) sobre las 5 configuraciones de la Actividad 7 respecto a `arm_base_link` (coincidencia `< 0.01 mm` frente al árbol TF en RViz2):

| Configuración | $q$ `[q1, q2, q3, q4]` (°) | $x$ (mm) | $y$ (mm) | $z$ (mm) | Roll / Pitch / Yaw (°) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Config 1 (HOME) | `[0, 0, 0, 0]` | `0.00` | `0.00` | `336.50` | `-90.0 / -90.0 / 0.0` |
| Config 2 | `[25, 25, 20, -20]` | `133.86` | `62.42` | `290.21` | `-90.0 / -65.0 / 25.0` |
| Config 3 | `[-35, 35, -30, 30]` | `93.09` | `-65.18` | `303.03` | `-90.0 / -55.0 / -35.0` |
| Config 4 | `[85, -20, 55, 25]` | `8.31` | `94.99` | `270.76` | `-90.0 / -30.0 / 85.0` |
| Config 5 | `[80, -35, 55, -45]` | `-10.13` | `-57.44` | `304.68` | `90.0 / -65.0 / -100.0` |

### 5.2. Cinemática inversa analítica $(x, y, z, \theta)$ (`ros2 run lab05_code ik`)
1. Calcula $q_1 = \operatorname{atan2}(y, x)$ y ubica el centro de muñeca $(r_w, z_w)$ a partir del cabeceo $\theta$ ($\phi = 90^\circ - \theta = q_2 + q_3 + q_4$).
2. Resuelve por ley de cosenos las dos ramas (**codo arriba** y **codo abajo**) clasificándolas por $z_{\text{codo}} = L_1 + L_2\cos q_2$.
3. Filtra ramas fuera de `safe_limits.yaml`, rechaza puntos inalcanzables (`dist_muneca > 199.0 mm`, probado con `(400, 0, 200) mm` donde `348.6 mm > 199.0 mm`), selecciona la rama más cercana a `q_actual` y alcanza `err_FK <= 0.0008 mm`.

---

## 6. Enseñanza de poses YAML y trazado de figuras (Actividades 13–14)

- **Actividad 13 (*Teach & Repeat*):** Archivo `./poses/teach_repeat_poses.yaml` con **8 poses** nombradas (`Home_Inicial` → `Retorno_Seguro`), edición de tiempos de transición, reproducción en orden y parada segura desde Web Studio o `grabar_demos_sim.sh`.
- **Actividad 14 (Trazado virtual por IK en RViz2):** Puntos cartesianos en plano frontal (`X = 165 mm`, tamaño `60 mm`) resueltos por `ik_solve` con publicación de línea 3D en `/tcp_trajectory` (y retracción de `-25 mm` en `X` entre trazos de `A G`):

```bash
ros2 run lab05_code tracing --shape triangle --execute
ros2 run lab05_code tracing --shape square --execute
ros2 run lab05_code tracing --shape circle --execute
ros2 run lab05_code tracing --shape initials --execute
```

<div align="center">
  <table>
    <tr>
      <td align="center"><img src="./results/tracing/trazado_triangle.png" alt="Trazado triángulo" width="210"><br><em>Triángulo</em></td>
      <td align="center"><img src="./results/tracing/trazado_square.png" alt="Trazado cuadrado" width="210"><br><em>Cuadrado</em></td>
      <td align="center"><img src="./results/tracing/trazado_circle.png" alt="Trazado círculo" width="210"><br><em>Círculo</em></td>
      <td align="center"><img src="./results/tracing/trazado_initials.png" alt="Trazado iniciales AG" width="210"><br><em>Iniciales A G</em></td>
    </tr>
  </table>
</div>

---

## 7. Coreografía musical robótica por FFT y patrones rítmicos (Actividad 15)

Para sincronizar la coreografía sobre **Opción 1 — *Chipi Chipi Chapa Chapa*** (`147.7 BPM`, `./choreography/coreografia_chipi_chipi.yaml`):

1. **Análisis espectral (FFT):** Se analizó la pista (`./choreography/audio/CancionRob_tica.mp3`) para detectar el tempo (`147.7 BPM`), los pulsos y los instantes de cambio musical.
2. **Planeación temporal en YAML:** Se especificaron los tiempos aproximados de transición (`142 keyframes`, interpolación a `50 Hz`) y las posiciones objetivo de los cinco motores, reutilizando bloques rítmicos repetitivos en estrofas y coros (bombeo arriba/abajo, giro alternado de base, avance/retroceso, pausas horizontales en *"amigos"* `36 s` y *"contigo"* `42 s`, y muñeca acelerando en el *BOOOM* `56–60 s`).
3. **Validación y ejecución autónoma (`62.0 s` de `HOME` a `HOME`):**
   ```bash
   ros2 run lab05_code choreography --yaml ./choreography/coreografia_chipi_chipi.yaml --validate-only
   ros2 run lab05_code choreography --yaml ./choreography/coreografia_chipi_chipi.yaml
   ```
   Rangos verificados: `waist: 120°`, `shoulder: 102°`, `elbow: 126°`, `wrist: 104°`, `gripper: 75°` (`0` violaciones de límites).

<div align="center">
  <img src="./results/choreography/coreografia_chipi_chipi.png" alt="Coreografía Chipi Chipi Chapa Chapa en simulación" width="760"><br>
  <em>Figura 7.1: Evolución articular, altura del TCP y cabeceo horizontal durante los 62 s de la coreografía.</em>
</div>

---

## 8. Plano de planta y diagramas

<div align="center">
  <img src="./Plano_Lab5/PincherX-100.jpg" alt="Plano de planta Phantom X Pincher X100" width="660"><br>
  <em>Figura 8.1: Plano dimensional de referencia del Phantom X Pincher X100.</em>
</div>

---

## 9. Presentación, evidencias y videos demostrativos

- **Presentación en Canva (10 diapositivas con notas del presentador):** [Ver presentación en Canva](https://www.canva.com/d/ffpCoz7NvjKhED_)
- **Guion de exposición y captura:** [`presentacion/GUION_PRESENTACION_Y_GRABACION.md`](./presentacion/GUION_PRESENTACION_Y_GRABACION.md)
- **Ejecutor automático de demos en simulación:** `./grabar_demos_sim.sh` (`launch`, `video1`, `video2`)

### 9.1 Checklist de entrega
- [x] Descripción de la solución y arquitectura en ROS 2 Lyrical Luth
- [x] Diagrama de flujo y tabla DH / cinemática inversa analítica
- [x] Código fuente limpio sin carpetas `build/`, `install/` ni `log/`
- [x] Plano de planta (`Plano_Lab5/PincherX-100.jpg` y `diagrama_dh_dimensiones.png`)
- [x] Gráficas en simulación (calibración, interpolación, trayectoria sinusoidal, trazado de figuras y coreografía)
- [ ] Video de presentación y demostración de actividades (con intro oficial LabSIR)
- [ ] Video completo de la coreografía robótica ($\ge 45\text{ s}$, con audio sincronizado e intro oficial LabSIR)

### 9.2 Videos demostrativos (Intro oficial LabSIR)
- **Intro oficial LabSIR:** `https://drive.google.com/file/d/1wSxw7m7n5hXOtkc8C0H0lLAxTx3BqQSe/view?usp=sharing`  
*(Los archivos `.mp4` se alojan externamente en YouTube/Drive debido al límite de tamaño de archivo en GitHub).*

<!-- Reemplazar VIDEO_ID_LAB5_PRES y VIDEO_ID_LAB5_DEMO con los enlaces finales de YouTube/Drive y descomentar:
- **Video 1 — Presentación técnica (10 diapositivas):** https://www.youtube.com/watch?v=VIDEO_ID_LAB5_PRES
- **Video 2 — Demostración en RViz2 (Act. 4, 7–8, 13–14 y Coreografía 62 s):** https://www.youtube.com/watch?v=VIDEO_ID_LAB5_DEMO
-->

---

## 10. Aprendizajes, dificultades y conclusiones

### Aprendizajes clave
- **Cinemática DH e inversa analítica:** Parametrizar correctamente el desfase de $-90^\circ$ en el hombro y desacoplar el centro de muñeca permitió alcanzar reconstrucciones por debajo de `0.001 mm` respecto a los marcos TF de RViz2, discriminando ramas *codo arriba* y *codo abajo*.
- **Planificación polinómica y seguimiento:** La interpolación cúbica ($C^1$) y quíntica ($C^2$) suprimió discontinuidades de velocidad frente al tramo lineal, mientras que las pruebas sinusoidales evidenciaron el crecimiento del RMSE (`0.49°` a `1.98°`) con amplitud y frecuencia debido al muestreo discreto a `30 Hz`.
- **Sincronización musical por FFT:** Identificar ritmos y cambios con análisis FFT permitió traducir una estructura musical repetitiva en keyframes YAML precisos sin saturar las articulaciones.

### Dificultades y soluciones
- **Renderizado de RViz2 en WSLg (Ogre GLX vs. Wayland):** Se resolvió forzando `QT_QPA_PLATFORM=xcb` dentro de los archivos launch de `pincher_description`.
- **Descubrimiento DDS en WSL2 (`Mirrored`):** Se estandarizó `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp` y se guardó la ejecución física detrás del parámetro `use_hardware:=false` para permitir pruebas completas en simulación.

### Conclusiones
- **Ariel Giovanni Cárdenas Santisteban (Grupo 5B):** Validar todo el sistema en simulación sobre ROS 2 Lyrical Luth y RViz2 antes de cualquier despliegue físico permitió verificar la cadena cinemática directa e inversa con precisión submilimétrica, cuantificar el error dinámico en lazo discreto y blindar cada movimiento mediante límites seguros en `safe_limits.yaml`, interpolación suave y retorno automático a `HOME`. Asimismo, contar con una arquitectura modular tanto en Web Studio como en nodos CLI garantizó reproducibilidad y seguridad en las 15 actividades y en la coreografía autónoma de `62 s`.

---

## 11. Referencias

1. LabSIR UNAL. *PhantomX Pincher X100 con ROS 2 Lyrical*. https://github.com/labsir-un/Robotica_2026-II_PhantomX_Pincher_X100_ROS2_Lyrical
2. LabSIR UNAL. *KIT Phantom X Pincher ROS 2*. https://github.com/labsir-un/KIT_Phantom_X_Pincher_ROS2
3. LabSIR UNAL. *Modelos 3D KIT Phantom Pincher X100*. https://github.com/labsir-un/3DModels_KIT_Phantom_Pincher_X100
4. Pacheco D., Mora J., Pinilla A. *Laboratorio 05 — Phantom Pincher X100 (referencia)*. https://github.com/dupachecor/Robotica-UNAL
