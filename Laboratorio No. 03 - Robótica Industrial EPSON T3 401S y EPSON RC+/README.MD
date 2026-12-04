# Laboratorio 3 — Robótica Industrial: Análisis y Operación del Manipulador EPSON T3-401S
### EPSON T3-401S (SCARA) · Controlador Integrado · EPSON RC+ 7.0 · SPEL+

<div align="center">

[![EPSON T3-401S](https://img.shields.io/badge/Robot-EPSON%20T3--401S-00B0B9.svg)](#)
[![Arquitectura](https://img.shields.io/badge/Arquitectura-SCARA%204%20GDL-blue.svg)](#)
[![Software](https://img.shields.io/badge/Software-EPSON%20RC%2B%207.0-003399.svg)](#)
[![Lenguaje](https://img.shields.io/badge/Lenguaje-SPEL%2B-informational.svg)](#)

**Universidad Nacional de Colombia — Sede Bogotá**  
**Facultad de Ingeniería · Departamento de Ingeniería Mecánica y Mecatrónica · LabSIR**  
**Asignatura:** Robótica (2026-II)  
**Grupo 5B:** Ariel Giovanni Cárdenas Santisteban · Kennet Jared Cruz Machuca

</div>

---

## Índice
1. [Descripción general y objetivos](#1-descripción-general-y-objetivos)
2. [Comparación técnica: EPSON T3-401S vs. Motoman MH6 vs. ABB IRB 140](#2-comparación-técnica-epson-t3-401s-vs-motoman-mh6-vs-abb-irb-140)
3. [Configuraciones iniciales del EPSON T3-401S (`Home`)](#3-configuraciones-iniciales-del-epson-t3-401s-home)
4. [Operación manual del manipulador EPSON T3-401S y niveles de velocidad](#4-operación-manual-del-manipulador-epson-t3-401s-y-niveles-de-velocidad)
5. [Software EPSON RC+ 7.0, tipos de trayectorias y comparación con RoboDK y RobotStudio](#5-software-epson-rc-70-tipos-de-trayectorias-y-comparación-con-robodk-y-robotstudio)
6. [Diseño técnico del gripper neumático por vacío y configuración de E/S digitales](#6-diseño-técnico-del-gripper-neumático-por-vacío-y-configuración-de-es-digitales)
7. [Plano de planta, lógica del patrón de caballo y programación en SPEL+](#7-plano-de-planta-lógica-del-patrón-de-caballo-y-programación-en-spel)
8. [Resultados, evidencias y videos demostrativos](#8-resultados-evidencias-y-videos-demostrativos)
9. [Aprendizajes, dificultades y conclusiones](#9-aprendizajes-dificultades-y-conclusiones)
10. [Referencias](#10-referencias)

---

## 1. Descripción general y objetivos

En esta práctica se analiza, programa y opera el manipulador industrial SCARA **EPSON T3-401S** en el laboratorio **LabSIR** de la Universidad Nacional de Colombia, contrastando sus características técnicas y su entorno de programación (**EPSON RC+ 7.0** y lenguaje **SPEL+**) frente a los manipuladores antropomórficos de 6 GDL trabajados previamente (**ABB IRB 140** en el Laboratorio 1 y **Yaskawa Motoman MH6** en el Laboratorio 2).

El desarrollo integra el estudio operativo del robot (configuración `Home`, operación manual en modos articular y cartesiano, y niveles de velocidad), el diseño e integración de un **gripper neumático por vacío** comandado mediante las entradas/salidas digitales del robot, y la programación, simulación y ejecución física de una trayectoria que manipula **dos huevos** de manera alternada sobre todas las posiciones de una **cubeta de 30 posiciones (6×5)** siguiendo exclusivamente el **patrón de movimiento del caballo en el ajedrez**.

### Objetivos y resultados de aprendizaje
- Comprender y comparar las características técnicas del manipulador **EPSON T3-401S** frente al **Motoman MH6** y el **ABB IRB 140**.
- Identificar y describir las configuraciones iniciales del **EPSON T3-401S**, incluyendo la definición y uso de la posición de **`Home`**.
- Realizar movimientos manuales en distintos modos de operación (**articulaciones** y **cartesiano**: traslaciones y rotaciones en $X, Y, Z$) y controlar los **niveles de velocidad manual**.
- Comprender las aplicaciones principales de **EPSON RC+ 7.0**, su comunicación con el manipulador y los tipos de trayectorias disponibles.
- Comparar y analizar las diferencias entre **EPSON RC+ 7.0**, **RoboDK** y **RobotStudio**.
- Diseñar un **gripper neumático por vacío** con E/S digitales capaz de levantar y manipular un huevo de forma segura y estable.
- Diseñar, simular en **EPSON RC+ 7.0** y ejecutar físicamente en el **EPSON T3-401S** la trayectoria alternada de dos huevos en una cubeta 6×5 con patrón de caballo de ajedrez.

### Estructura del directorio

```text
Laboratorio No. 03 - Robótica Industrial EPSON T3 401S y EPSON RC+/
├── README.MD                 # Informe técnico y documentación principal de la práctica
├── CAD/                      # Modelos 3D del acople y soporte del gripper neumático
├── Planos/                   # Plano de planta (cubeta 6×5 y huevos) y diagrama esquemático neumático/E-S
├── SPEL/                     # Proyecto EPSON RC+ 7.0 (.sprj, Main.prg, IOLabels.dat, robot1.pts) y anexo SPEL+
└── Resultados/               # Capturas de EPSON RC+ 7.0, Jog & Teach, fotos de la celda, gripper y pruebas físicas
```

---

## 2. Comparación técnica: EPSON T3-401S vs. Motoman MH6 vs. ABB IRB 140

> [!NOTE]
> *Completar y verificar cada parámetro con las hojas de datos oficiales del EPSON T3-401S, Yaskawa Motoman MH6 y ABB IRB 140.*

| Característica | EPSON T3-401S | Yaskawa Motoman MH6 | ABB IRB 140 (`IRB 140-6/0.8`) |
|---|---|---|---|
| **Fabricante** | Epson | Yaskawa Motoman | ABB Robotics |
| **Arquitectura / Tipo** | SCARA | Antropomórfico (Articulado) | Antropomórfico (Articulado) |
| **Grados de libertad** | `4` (`J1`–`J4`) | `6` (`S`, `L`, `U`, `R`, `B`, `T`) | `6` (`J1`–`J6`) |
| **Controlador** | *[Por completar]* | DX100 | IRC5 |
| **Carga máxima (Payload)** | *[Por completar]* | `6 kg` | `6 kg` |
| **Alcance máximo** | *[Por completar]* | `1422 mm` H / `2486 mm` V | `810 mm` H / `1243 mm` V |
| **Repetibilidad** | *[Por completar]* | `±0.08 mm` | `0.03 mm` (ISO 9283) |
| **Velocidad máxima** | *[Por completar]* | `S: 220`, `L: 200`, `U: 220`, `R: 410`, `B: 410`, `T: 610 °/s` | `J1: 200`, `J2: 200`, `J3: 260`, `J4: 360`, `J5: 360`, `J6: 450 °/s` |
| **Masa del manipulador** | *[Por completar]* | `~130 kg` | `98 kg` (sin cables) |
| **Opciones de montaje** | *[Por completar]* | Piso, pared o techo | Piso, invertido o pared |
| **Grado de protección (IP)** | *[Por completar]* | `IP54` (cuerpo) / `IP67` (muñeca) | `IP67` integral |
| **Software / Lenguaje** | EPSON RC+ 7.0 (`SPEL+`) | RoboDK / MotoSim (`INFORM`) | RobotStudio (`RAPID`) |
| **Aplicaciones típicas** | *[Por completar]* | Manipulación, alimentación, ensamblaje, soldadura, empaque | Manipulación flexible, ensamblaje, dispensado, salas limpias |

---

## 3. Configuraciones iniciales del EPSON T3-401S (`Home`)

*[Describir qué es la posición `Home` en el EPSON T3-401S, cómo se define y configura en EPSON RC+ 7.0, y registrar los valores articulares reales verificados en el laboratorio.]*

| Articulación | Tipo de movimiento | Posición `Home` | Observación geométrica |
|:---:|---|:---:|---|
| **`J1`** | Rotación brazo 1 (hombro) | *[Por completar]* | *[Por completar]* |
| **`J2`** | Rotación brazo 2 (codo) | *[Por completar]* | *[Por completar]* |
| **`J3`** | Traslación vertical (eje Z) | *[Por completar]* | *[Por completar]* |
| **`J4`** | Rotación de herramienta (eje U) | *[Por completar]* | *[Por completar]* |

<!--
<div align="center">
  <img src="./Resultados/home_epson_t3.png" alt="Configuración Home en EPSON RC+ 7.0" width="520"><br>
  <em>Figura 3.1: Verificación de la posición Home del manipulador EPSON T3-401S en EPSON RC+ 7.0.</em>
</div><br>
-->

---

## 4. Operación manual del manipulador EPSON T3-401S y niveles de velocidad

### 4.1 Modos de movimiento manual (articulaciones y cartesiano)
*[Describir el procedimiento paso a paso en `Robot Manager` → `Jog & Teach` de EPSON RC+ 7.0 (o Teach Pendant TP si aplica) para activar motores, cambiar entre modo articular (`Joint`) y modos cartesianos (`World`, `Tool`, `Local`), y consideraciones de seguridad.]*

### 4.2 Traslaciones y rotaciones en los ejes $X, Y, Z$ y teclas utilizadas

| Modo | Eje / Articulación | Controles / Teclas en EPSON RC+ 7.0 | Efecto sobre el manipulador |
|:---:|:---:|:---:|---|
| **`Joint`** | `J1`, `J2`, `J3`, `J4` | *[Por completar]* | Movimiento independiente de cada articulación |
| **`World` (Cartesiano)** | `X`, `Y`, `Z` | *[Por completar]* | Traslación lineal del TCP respecto al marco base |
| **`World` (Cartesiano)** | `U` (Rotación en $Z$) | *[Por completar]* | Rotación del efector final alrededor del eje $Z$ |

### 4.3 Niveles de velocidad manual y visualización en pantalla
- **¿Cómo se realiza el cambio entre niveles de velocidad?**  
  *[Explicar el cambio entre niveles de velocidad en `Jog & Teach` y la relación con `Power Low` / `Power High`.]*
- **¿Cómo se identifica en la pantalla el nivel establecido?**  
  *[Describir los indicadores visuales en la interfaz de EPSON RC+ 7.0 y adjuntar captura.]*

| Nivel de velocidad | Indicador en pantalla | Uso típico / Recomendación |
|---|:---:|---|
| *[Por completar]* | *[Por completar]* | *[Por completar]* |

<!--
<div align="center">
  <img src="./Resultados/jog_and_teach_velocidad.png" alt="Panel Jog and Teach y niveles de velocidad en EPSON RC+ 7.0" width="520"><br>
  <em>Figura 4.1: Interfaz Jog & Teach en EPSON RC+ 7.0 mostrando modo de movimiento y nivel de velocidad activo.</em>
</div><br>
-->

---

## 5. Software EPSON RC+ 7.0, tipos de trayectorias y comparación con RoboDK y RobotStudio

### 5.1 Aplicaciones principales y qué hace EPSON RC+ 7.0 para mover el manipulador
*[Explicar las funcionalidades clave de EPSON RC+ 7.0 (entorno de desarrollo SPEL+, simulador 3D, Robot Manager, I/O Monitor, enseñanza de puntos, depuración) y el flujo interno para planificar cinemática, interpolar trayectorias y comandar los servomotores del robot.]*

### 5.2 Comunicación entre EPSON RC+ 7.0 y el manipulador EPSON T3-401S
*[Detallar la conexión física (USB / Ethernet al controlador integrado del T3-401S), selección de conexión en la barra de herramientas de EPSON RC+ 7.0, modo virtual vs. robot físico y descarga/ejecución de proyectos.]*

### 5.3 Tipos de trayectorias en EPSON RC+ 7.0 y comparación con RoboDK y RobotStudio

| Instrucción SPEL+ (EPSON RC+ 7.0) | Descripción del movimiento | Equivalente en RoboDK | Equivalente en RobotStudio (RAPID) |
|---|---|---|---|
| **`Go`** | *[Por completar]* | `MoveJ` | `MoveJ` |
| **`Move`** | *[Por completar]* | `MoveL` | `MoveL` |
| **`Jump`** | *[Por completar — movimiento tipo arco/compuerta característico SCARA]* | Secuencia manual (`MoveL` subida + `MoveJ` + `MoveL` bajada) | Secuencia manual o `Offs` + `MoveL`/`MoveJ` |
| **`Arc` / `Arc3`** | *[Por completar]* | `MoveC` | `MoveC` |

### 5.4 Comparación entre EPSON RC+ 7.0, RoboDK y RobotStudio

| Criterio | EPSON RC+ 7.0 | RoboDK | RobotStudio |
|---|---|---|---|
| **Fabricantes soportados** | Exclusivo **EPSON** | Multi-marca | Exclusivo **ABB** |
| **Lenguaje / API** | **SPEL+** (sintaxis tipo BASIC) | Python API, C#, C++, MATLAB | **RAPID** |
| **Fidelidad del controlador** | *[Por completar]* | Aproximación por driver/postprocesador | Controlador virtual IRC5 completo |
| **Ventajas principales** | *[Por completar]* | Versatilidad multi-marca e integración Python | Alta fidelidad de tiempos, dinámica y E/S ABB |
| **Limitaciones** | *[Por completar]* | Menor fidelidad en lógica interna de E/S | Limitado al ecosistema ABB |
| **Aplicaciones típicas** | *[Por completar]* | Prototipado rápido y celdas heterogéneas | Puesta en marcha de celdas industriales ABB |

**Significado y valoración de cada herramienta para el equipo:**  
*[Redactar la reflexión del equipo contrastando lo aprendido en los Laboratorios 1, 2 y 3.]*

---

## 6. Diseño técnico del gripper neumático por vacío y configuración de E/S digitales

### 6.1 Arquitectura neumática y componentes utilizados
*[Describir el funcionamiento del sistema de vacío (alimentación de aire comprimido, electroválvula, generador de vacío / eyector Venturi, ventosa para manipulación segura de huevos, racores y mangueras) y el criterio de selección para no fracturar la cáscara.]*

| Componente | Especificación / Referencia | Función en el sistema |
|---|---|---|
| **Ventosa neumática** | *[Por completar]* | Sujeción suave y estable del huevo por vacío |
| **Electroválvula** | *[Por completar]* | Conmutación del flujo de aire comandada por salida digital |
| **Generador de vacío (Venturi) / Bomba** | *[Por completar]* | Generación de presión negativa para succión |
| **Soporte / Acople mecánico (CAD)** | *[Ver carpeta [`CAD/`](./CAD/)]* | Fijación de la ventosa al eje `J4` del EPSON T3-401S |
| **Tubería y racores** | *[Por completar]* | Conducción neumática segura sin interferencia con el brazo |

### 6.2 Diagrama esquemático y diseño CAD
*[Adjuntar el diagrama esquemático neumático/eléctrico alojado en [`Planos/`](./Planos/) y vistas del acople en [`CAD/`](./CAD/) / [`Resultados/`](./Resultados/).]*

<!--
<div align="center">
  <img src="./Planos/esquema_gripper_neumatico.png" alt="Diagrama esquemático del gripper neumático" width="540"><br>
  <em>Figura 6.1: Diagrama esquemático del sistema neumático por vacío y conexión con las E/S del EPSON T3-401S.</em>
</div><br>
-->

### 6.3 Configuración de entradas y salidas digitales (`IOLabels`)

| Etiqueta (`IOLabels`) | Tipo (DI / DO) | Canal / Bit | Elemento conectado | Comportamiento en SPEL+ (`On` / `Off` / `Sw`) |
|---|:---:|:---:|---|---|
| *[Ej. `Vacuo_On`]* | `DO` | *[Bit]* | Electroválvula de vacío | *[Por completar]* |
| *[Ej. `Soplado` / `Release`]* | `DO` | *[Bit]* | Liberación / descarga de vacío *(si aplica)* | *[Por completar]* |
| *[Ej. `Sensor_Vacuo` / `Start`]* | `DI` | *[Bit]* | Vacuostato / pulsador *(si aplica)* | *[Por completar]* |

---

## 7. Plano de planta, lógica del patrón de caballo y programación en SPEL+

### 7.1 Plano de planta (cubeta 6×5 y posiciones iniciales de los huevos)
*[Incluir el plano de planta acotado con la ubicación del manipulador EPSON T3-401S, su envolvente de trabajo (alcance $400\text{ mm}$), la cubeta de 30 posiciones (6×5), el origen del sistema local y las posiciones iniciales de los dos huevos en los extremos.]*

- **Archivo del plano:** [`Planos/`](./Planos/)

<!--
<div align="center">
  <img src="./Planos/plano_planta_cubeta.png" alt="Plano de planta de la estación EPSON T3-401S y cubeta de huevos 6x5" width="560"><br>
  <em>Figura 7.1: Plano de planta con la ubicación de la cubeta 6×5 y posiciones iniciales de ambos huevos.</em>
</div><br>
-->

### 7.2 Estrategia de movimiento alternado con patrón de caballo de ajedrez
*[Explicar el modelado de la cuadrícula $6 \times 5$ (30 celdas), la numeración de posiciones, las posiciones iniciales en extremos opuestos para el Huevo A y el Huevo B, y la secuencia exacta de saltos en "L" ($\pm 2$ en un eje y $\pm 1$ en el eje perpendicular) alternando un movimiento por huevo hasta cubrir las 30 posiciones sin colisiones ni ocupación simultánea de una misma celda.]*

### 7.3 Diagrama de flujo de la rutina

```mermaid
flowchart TD
    Start(["Inicio: Main()"]) --> Init["Motor On · Power Low · Configurar Speed/Accel<br>Ir a posición Home"]
    Init --> Setup["Inicializar tabla de coordenadas (cubeta 6x5)<br>y secuencia de saltos de caballo (Huevo A y Huevo B)"]
    Setup --> CheckDone{"¿Se han visitado las<br>30 posiciones de la cubeta?"}
    CheckDone -- "No" --> MoveA["Mover Huevo A a siguiente celda válida (salto en L):<br>Jump origen -> Activar vacío -> Jump destino -> Soltar"]
    MoveA --> CheckMid{"¿Quedan movimientos<br>para Huevo B?"}
    CheckMid -- "Sí" --> MoveB["Mover Huevo B a siguiente celda válida (salto en L):<br>Jump origen -> Activar vacío -> Jump destino -> Soltar"]
    MoveB --> CheckDone
    CheckMid -- "No" --> CheckDone
    CheckDone -- "Sí" --> EndHome["Desactivar salidas digitales<br>Retornar a Home · Motor Off"]
    EndHome --> End(["Fin de la rutina"])
```

### 7.4 Arquitectura del proyecto EPSON RC+ 7.0 y anexo de código

El proyecto completo de EPSON RC+ 7.0 y el código fuente en lenguaje **SPEL+** se adjuntan en la carpeta [`SPEL/`](./SPEL/):

| Archivo / Módulo | Ubicación | Función principal |
|---|---|---|
| `Main.prg` | [`SPEL/`](./SPEL/) | Rutina principal y subrutinas de toma, transporte en patrón de caballo y depósito |
| `robot1.pts` | [`SPEL/`](./SPEL/) | Tabla de puntos enseñados / referenciados de la cubeta 6×5 |
| `IOLabels.dat` | [`SPEL/`](./SPEL/) | Definición de etiquetas de entradas y salidas digitales |
| `*.sprj` | [`SPEL/`](./SPEL/) | Archivo de proyecto de EPSON RC+ 7.0 |

---

## 8. Resultados, evidencias y videos demostrativos

### 8.1 Evidencias gráficas (simulación en EPSON RC+ 7.0 y montaje físico)

*[Agregar capturas de la simulación 3D en EPSON RC+ 7.0, el montaje físico del gripper neumático y las pruebas con la cubeta de huevos en el LabSIR.]*

<!--
| Simulación en EPSON RC+ 7.0 | Implementación física en LabSIR |
|:---:|:---:|
| <img src="./Resultados/simulacion_epson_rc.png" alt="Simulación en EPSON RC+ 7.0" width="380"> | <img src="./Resultados/montaje_fisico_epson.jpg" alt="Implementación física en EPSON T3-401S" width="380"> |
| *Figura 8.1: Simulación 3D de la trayectoria de caballo en EPSON RC+ 7.0.* | *Figura 8.2: Montaje físico del EPSON T3-401S, gripper neumático y cubeta 6×5.* |
-->

### 8.2 Video de simulación y ejecución física de la trayectoria (Intro LabSIR)
*[Adjuntar enlace y miniatura de YouTube con la introducción oficial del LabSIR mostrando la simulación completa en EPSON RC+ 7.0 y su implementación física en el manipulador EPSON T3-401S.]*

<!--
<div align="center">

[![Video Simulación y Ejecución Lab 3 - EPSON T3-401S](https://img.youtube.com/vi/VIDEO_ID_1/maxresdefault.jpg)](https://www.youtube.com/watch?v=VIDEO_ID_1)

*Haz clic en la imagen superior para reproducir el video en YouTube*  
**Enlace directo:** [https://www.youtube.com/watch?v=VIDEO_ID_1](https://www.youtube.com/watch?v=VIDEO_ID_1)

</div>
-->

### 8.3 Video demostrativo del gripper neumático levantando un huevo (Intro LabSIR)
*[Adjuntar enlace y miniatura de YouTube con la introducción oficial del LabSIR demostrando el funcionamiento seguro y estable del gripper neumático levantando un huevo.]*

<!--
<div align="center">

[![Video Gripper Neumático Lab 3 - EPSON T3-401S](https://img.youtube.com/vi/VIDEO_ID_2/maxresdefault.jpg)](https://www.youtube.com/watch?v=VIDEO_ID_2)

*Haz clic en la imagen superior para reproducir el video en YouTube*  
**Enlace directo:** [https://www.youtube.com/watch?v=VIDEO_ID_2](https://www.youtube.com/watch?v=VIDEO_ID_2)

</div>
-->

---

## 9. Aprendizajes, dificultades y conclusiones

### Aprendizajes clave
- *[Por completar con la experiencia del equipo tras la simulación y práctica en LabSIR.]*

### Dificultades encontradas y soluciones implementadas
- *[Por completar con los retos mecánicos, neumáticos, de cinemática SCARA y de planificación del recorrido de caballo.]*

### Conclusiones
- *[Por completar.]*

---

## 10. Referencias
- Universidad Nacional de Colombia — Curso de Robótica (2026-II). *Guía Laboratorio No. 03 — Robótica Industrial: Análisis y Operación del Manipulador EPSON T3-401S*.
- Seiko Epson Corporation. *EPSON T-Series Manipulator Manual (T3-401S)*.
- Seiko Epson Corporation. *EPSON RC+ 7.0 User's Guide & SPEL+ Language Reference*.
- Yaskawa Motoman. *Referencia técnica — Controlador DX100 / Manipulador Motoman MH6*.
- ABB Robotics (2020). *Product specification — IRB 140-6/0.8 / IRB 140T-6/0.8* (Document ID: 3HAC041346-001, Rev. Q).
