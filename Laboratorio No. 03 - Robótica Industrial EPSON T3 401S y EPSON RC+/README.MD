# Laboratorio 3 — Robótica Industrial: Análisis y Operación del Manipulador EPSON T3-401S
### EPSON T3-401S (SCARA) · Controlador Integrado · EPSON RC+ 7.5.2 · SPEL+

<div align="center">

[![EPSON T3-401S](https://img.shields.io/badge/Robot-EPSON%20T3--401S-00B0B9.svg)](#)
[![Arquitectura](https://img.shields.io/badge/Arquitectura-SCARA%204%20GDL-blue.svg)](#)
[![Software](https://img.shields.io/badge/Software-EPSON%20RC%2B%207.5.2-003399.svg)](#)
[![Lenguaje](https://img.shields.io/badge/Lenguaje-SPEL%2B-informational.svg)](#)

**Universidad Nacional de Colombia — Sede Bogotá**  
**Facultad de Ingeniería · Departamento de Ingeniería Mecánica y Mecatrónica · LabSIR**  
**Asignatura:** Robótica (2026-II)  
**Grupo 5B:** Ariel Giovanni Cárdenas Santisteban · Kennet Jared Cruz Machuca

</div>

---

## Índice
1. [Descripción general y estructura](#1-descripción-general-y-estructura)
2. [Comparación técnica: EPSON T3-401S vs. Motoman MH6 vs. ABB IRB 140](#2-comparación-técnica-epson-t3-401s-vs-motoman-mh6-vs-abb-irb-140)
3. [Configuraciones iniciales del EPSON T3-401S (`Home`)](#3-configuraciones-iniciales-del-epson-t3-401s-home)
4. [Operación manual y niveles de velocidad](#4-operación-manual-y-niveles-de-velocidad)
5. [Software EPSON RC+ 7.0, trayectorias y comparación con RoboDK y RobotStudio](#5-software-epson-rc-70-trayectorias-y-comparación-con-robodk-y-robotstudio)
6. [Gripper neumático por vacío y configuración de E/S digitales](#6-gripper-neumático-por-vacío-y-configuración-de-es-digitales)
7. [Plano de planta, patrón de caballo y programación en SPEL+](#7-plano-de-planta-patrón-de-caballo-y-programación-en-spel)
8. [Resultados, evidencias y videos demostrativos](#8-resultados-evidencias-y-videos-demostrativos)
9. [Aprendizajes, dificultades y conclusiones](#9-aprendizajes-dificultades-y-conclusiones)
10. [Referencias](#10-referencias)

---

## 1. Descripción general y estructura

En esta práctica se analiza, programa y opera el manipulador SCARA **EPSON T3-401S** en el laboratorio **LabSIR**, comparándolo frente al **ABB IRB 140** (Lab 1) y el **Yaskawa Motoman MH6** (Lab 2). El desarrollo abarca la configuración inicial (`Home`), el manejo manual y control de velocidades en **EPSON RC+**, el diseño de un **gripper neumático por vacío** comandado por E/S digitales, y la programación en **SPEL+** de una rutina alternada de dos huevos que recorre las **30 posiciones de una cubeta (6×5)** siguiendo el movimiento del **caballo de ajedrez**.

```text
Laboratorio No. 03 - Robótica Industrial EPSON T3 401S y EPSON RC+/
├── README.MD                        # Documentación principal de la práctica
├── CAD/                             # Modelos 3D del acople del gripper neumático
├── Planos/                          # Plano de planta (cubeta 6×5) y esquema neumático/E-S
├── SPEL/                            # Proyecto EPSON RC+ (Junior_01) y código fuente SPEL+
│   ├── lab03.prg                    # Programa principal SPEL+ (UTF-8)
│   └── Junior_01/                   # Proyecto completo (.sprj, lab03.prg, robot1.pts, IOLabels.dat)
└── Resultados/                      # Capturas de EPSON RC+ y evidencias físicas en LabSIR
```

---

## 2. Comparación técnica: EPSON T3-401S vs. Motoman MH6 vs. ABB IRB 140

| Característica | EPSON T3-401S | Yaskawa Motoman MH6 | ABB IRB 140 (`IRB 140-6/0.8`) |
|---|---|---|---|
| **Fabricante / Tipo** | Epson · SCARA (*All-in-One*) | Yaskawa · Articulado | ABB · Articulado |
| **Grados de libertad** | `4` (`J1, J2` rot., `J3` lineal $Z$, `J4` rot. $U$) | `6` (`S, L, U, R, B, T`) | `6` (`J1`–`J6`) |
| **Controlador** | Integrado en base (AC 100–240 V) | Externo **DX100** | Externo **IRC5** |
| **Carga máxima** | `3 kg` máx. (`1 kg` nominal) | `6 kg` | `6 kg` |
| **Alcance máximo** | `400 mm` H (`225 + 175 mm`) · `150 mm` en $Z$ | `1422 mm` H / `2486 mm` V | `810 mm` H / `1243 mm` V |
| **Repetibilidad** | `±0.02 mm` (`J1–J3`) · `±0.02°` (`J4`) | `±0.08 mm` | `0.03 mm` (ISO 9283) |
| **Velocidad / Ciclo** | `J1+J2: 3700 mm/s`, `J3: 1000 mm/s`, `J4: 2600 °/s` · Ciclo `0.54 s` | `S:220, L:200, U:220, R:410, B:410, T:610 °/s` | `J1:200, J2:200, J3:260, J4:360, J5:360, J6:450 °/s` |
| **Masa del robot** | `16 kg` (sin cables) | `~130 kg` | `98 kg` (sin cables) |
| **Encoders** | Absolutos sin batería | Absolutos con batería | Absolutos con batería |
| **Montaje / IP** | Mesa · Estándar interior (`IP20` eq.) | Piso, pared o techo · `IP54/IP67` | Piso, invertido o pared · `IP67` |
| **E/S y neumática** | `18 DI / 12 DO` usuario · `6 DI / 4 DO` mano · líneas `2×Ø6, 1×Ø4 mm` | E/S en gabinete DX100 | Módulos IRC5 (DSQC 652) |
| **Software / Lenguaje** | **EPSON RC+ 7.0** (`SPEL+`) | **RoboDK** / MotoSim (`INFORM` / Python) | **RobotStudio** (`RAPID`) |
| **Comunicación PC** | USB directo / Ethernet | Ethernet (`MotomanHSE`) | Ethernet / Servicio |
| **Aplicaciones típicas** | *Pick & place* rápido, electrónica, empaque liviano | Celdas amplias, soldadura, paletizado | Ensamble, dispensado, ambientes exigentes |

**Síntesis:** El **EPSON T3-401S** ofrece la mayor repetibilidad (`±0.02 mm`), gran rapidez en plano horizontal (`0.54 s`) y mínima huella al integrar el controlador en su base (`16 kg`). Aunque no posee orientaciones 3D en $R_x/R_y$ ni el alcance/carga del **MH6** o el **IRB 140**, resulta el manipulador más eficiente para tareas verticales repetitivas sobre una matriz plana.

---

## 3. Configuraciones iniciales del EPSON T3-401S (`Home`)

El **EPSON T3-401S** cuenta con **encoders absolutos sin batería**, por lo que conserva su posición al encender sin búsqueda mecánica de origen. Su postura **`Home`** es definida por el usuario desde `Tools → Robot Manager → Home Config` (o por consola SPEL+) mediante dos parámetros:

- **`HomeSet`:** Guarda los pulsos de encoder de cada articulación (`J1–J4`) para la posición de reposo (`HomeSet Pls(1), Pls(2), Pls(3), Pls(4)`). Es distinto de `Hofs`, que corresponde a la calibración de cero de fábrica.
- **`Hordr`:** Define el orden secuencial de retorno al ejecutar `Home`. Por seguridad en SCARA, el eje vertical `J3` se retrae en el **Paso 1** antes de mover los ejes horizontales `J1`, `J2` y `J4` en el **Paso 2** (`Hordr 4, 3, 8, 0` o `Step 1: J3`, `Step 2: J1, J2, J4`).

| Articulación | Movimiento | Rango nominal | Posición `Home` de referencia | Interpretación geométrica |
|:---:|---|:---:|:---:|---|
| **`J1`** | Rotación hombro | `±132°` | `0°` (`0` pulsos) | Brazo 1 alineado con el eje $+X$ |
| **`J2`** | Rotación codo | `±141°` | `0°` (`0` pulsos) | Brazo 2 extendido en línea (`X = 400 mm`) |
| **`J3`** | Traslación vertical ($Z$) | `0` a `-150 mm` | `0 mm` (`0` pulsos) | Caña retraída al máximo en zona segura superior |
| **`J4`** | Rotación efector ($U$) | `±360°` | `0°` (`0` pulsos) | Orientación angular neutra del eje terminal |

<div align="center">
  <img src="./Resultados/home_config_epson.png" alt="Configuración Home en EPSON RC+ 7.5.2" width="520"><br>
  <em>Figura 3.1: Pestaña <code>Home Config</code> en Robot Manager de EPSON RC+ 7.5.2 mostrando <code>Home Position</code> (<code>J1–J4 = 0</code> pulsos) y <code>Home Order</code> (<code>J3: Step 1</code>; <code>J1, J2, J4: Step 2</code>).</em>
</div><br>

---

## 4. Operación manual y niveles de velocidad

### 4.1 Procedimiento para movimiento manual y cambio de modo

1. Verificar `E-Stop` liberado y espacio de trabajo despejado; seleccionar la conexión activa (`USB` o `Virtual 1`) en la barra superior de **EPSON RC+**.
2. Abrir **`Tools → Robot Manager`** (`F6`), ingresar a **`Control Panel`**, activar **`Motor On`** y mantener **`Power Low`** (`< 250 mm/s` y baja rigidez de servo).
3. En la pestaña **`Jog & Teach`**, seleccionar el modo de coordenadas en **`Mode`**:
   - **`Joint`:** Mueve cada articulación (`J1–J4`) de forma independiente.
   - **`World`:** Traslada el TCP linealmente en $X, Y, Z$ y rota en $U$ respecto a la base.
   - **`Tool` / `Local`:** Movimiento cartesiano referido a la herramienta activa o a un marco local definido.

### 4.2 Controles de traslación y rotación en $X, Y, Z$

Por su arquitectura SCARA de 4 GDL, en modo cartesiano solo están activos **`X, Y, Z`** (traslación) y **`U`** (rotación alrededor de $Z$); los ejes `V` y `W` aparecen deshabilitados.

| Modo en `Jog & Teach` | Eje / Articulación | Botones en interfaz | Movimiento resultante |
|:---:|:---:|:---:|---|
| **`Joint`** | `J1`, `J2`, `J3`, `J4` | `J1±`, `J2±`, `J3±`, `J4±` | Giro de brazo 1/2, subida/bajada en $Z$ y giro de muñeca |
| **`World` / `Tool` / `Local`** | `X`, `Y`, `Z` | `+X/-X`, `+Y/-Y`, `+Z/-Z` | Traslación cartesiana lineal del TCP |
| **`World` / `Tool` / `Local`** | `U` (rotación en $Z$) | `-U` / `+U` | Rotación del efector sobre el eje vertical manteniendo $(X, Y, Z)$ |

### 4.3 Niveles de velocidad manual y visualización en pantalla

- **Cambio de nivel:** En **`Jog & Teach`** se alterna **`Speed`** entre **`Low`** y **`High`**, y en **`Jog Distance`** se escoge entre movimiento continuo (**`Continuous`**) o por pasos discretos (**`Long`**, **`Medium`**, **`Short`**). El régimen global **`Power Low` / `Power High`** se conmuta desde **`Control Panel`**.
- **Identificación en pantalla:** El nivel activo se observa directamente en el desplegable **`Speed`** y el selector radial de **`Jog Distance`** dentro de `Jog & Teach`, mientras que el estado de motores y potencia (`Power Low` / `Power High`) se muestra en `Control Panel` y en la barra de estado inferior de EPSON RC+.

| Control | Opciones | Identificación en interfaz | Uso recomendado |
|---|---|---|---|
| **`Speed`** | `Low` / `High` | Desplegable `Speed` en `Jog & Teach` | `Low` cerca de la cubeta; `High` en zona libre |
| **`Jog Distance`** | `Continuous` · `Long` · `Medium` (`1.0 mm/°`) · `Short` (`0.1 mm/°`) | Selector radial `Jog Distance` | `Continuous` para traslados; `Medium`/`Short` para centrar sobre el huevo |
| **`Power`** | `Low` (`< 250 mm/s`) / `High` (nominal) | `Control Panel` y barra de estado | `Power Low` obligatorio durante enseñanza manual y pruebas iniciales |

<div align="center">
  <img src="./Resultados/jog_and_teach_velocidad.png" alt="Panel Jog and Teach y niveles de velocidad en EPSON RC+ 7.5.2" width="540"><br>
  <em>Figura 4.1: Interfaz <code>Jog &amp; Teach</code> en EPSON RC+ 7.5.2 (<code>Robot 1: Junior, T3-401S</code>) mostrando modo <code>World</code>, velocidad <code>Low</code>, paso <code>Medium (1.000 mm/°)</code> y ejes activos <code>X, Y, Z, U</code>.</em>
</div><br>

---

## 5. Software EPSON RC+ 7.0, trayectorias y comparación con RoboDK y RobotStudio

### 5.1 Aplicaciones principales y ejecución de movimientos
**EPSON RC+ 7.0** integra en un solo entorno el editor/compilador **SPEL+**, simulador 3D, **Robot Manager** (enseñanza de puntos, `Home`, `Tools`, `Pallets`), **I/O Monitor** (`IOLabels.dat`) y módulos opcionales de visión/HMI. Para mover el manipulador, compila el programa SPEL+ al controlador (virtual o real), resuelve la **cinemática inversa SCARA** (incluyendo orientación de codo `Lefty`/`Righty`), verifica límites articulares y la altura `LimZ`, interpola trayectorias PTP o CP y comanda los lazos cerrados de los servomotores `J1–J4`.

### 5.2 Comunicación con el manipulador
Al integrar el controlador dentro de la base del **T3-401S**, el PC se comunica directamente mediante **cable USB** (driver incluido en EPSON RC+) o por **Ethernet (TCP/IP)**. Desde el selector `Connection` en la barra superior (`Setup → PC to Controller Communications`) se alterna entre el controlador virtual y el robot físico para descargar y ejecutar el proyecto.

### 5.3 Tipos de trayectorias en EPSON RC+ 7.0 vs. RoboDK y RobotStudio

| Instrucción SPEL+ | Interpolación | Descripción | RoboDK | RobotStudio (RAPID) |
|---|---|---|---|---|
| **`Go`** | Articular (PTP) | Movimiento rápido punto a punto controlado por `Speed`/`Accel` (%) | `MoveJ` | `MoveJ` |
| **`Move`** | Lineal (CP) | Línea recta exacta del TCP controlada por `SpeedS`/`AccelS` (`mm/s`) | `MoveL` | `MoveL` |
| **`Jump`** | Arco / Compuerta SCARA | Sube en $Z$ hasta `LimZ`, se traslada en PTP y desciende al destino | Secuencia manual (`MoveL`+`MoveJ`+`MoveL`) | Secuencia manual con `Offs()` |
| **`Arc` / `Arc3`** | Circular (CP) | Arco circular por punto intermedio hacia destino (2D / 3D) | `MoveC` | `MoveC` |
| **`TGo` / `TMove` / `BMove`** | Relativa (Tool / Base) | Desplazamiento incremental respecto a herramienta o base | `RelTool` / matrices | `RelTool()` / `Offs()` |

### 5.4 Comparación entre EPSON RC+ 7.0, RoboDK y RobotStudio

| Criterio | EPSON RC+ 7.0 | RoboDK | RobotStudio |
|---|---|---|---|
| **Robots soportados** | Exclusivo **EPSON** | **Multi-marca** | Exclusivo **ABB** |
| **Lenguaje / API** | **SPEL+** | Python API, C#, C++, MATLAB | **RAPID** |
| **Fidelidad del controlador** | Alta (emula lógica SPEL+, `LimZ` y E/S reales) | Media (driver/postprocesador sin firmware completo) | Muy alta (controlador virtual **IRC5** completo) |
| **Ventajas** | Muy ágil para SCARA, `Jump` nativo, USB directo e I/O Monitor inmediato | Versatilidad multi-marca e integración directa con Python | Máxima fidelidad en tiempos, periféricos y Smart Components |
| **Limitaciones** | Cerrado a EPSON; entorno CAD 3D básico | Menor fidelidad en retardos internos y E/S complejas | Cerrado a ABB; mayor curva de configuración inicial |
| **Uso típico** | *Pick & place* rápido y celdas SCARA | Prototipado, docencia y trayectorias algorítmicas | Ingeniería y puesta en marcha de celdas industriales ABB |

**Valoración del equipo:** Para el equipo, **RobotStudio** es el estándar industrial de mayor fidelidad para celdas complejas ABB; **RoboDK** destaca como plataforma versátil multi-marca ideal para integrar matemática y Python con robots como el MH6; y **EPSON RC+ 7.0** sobresale por su rapidez de puesta en marcha en tareas *pick & place* SCARA gracias a `SPEL+`, `Jump`, `Pallet` y la conexión USB directa.

---

## 6. Gripper neumático por vacío y configuración de E/S digitales

### 6.1 Componentes del sistema neumático

El efector final utiliza succión por vacío para sujetar y liberar huevos sin fracturar la cáscara, acoplado al eje `J4` mediante una platina metálica en `L` (configurada como **`Tool 1`**) y gobernado por las E/S digitales del robot.

| Componente | Especificación física implementada | Función |
|---|---|---|
| **Ventosa neumática** | Ventosa de fuelle en silicona blanca (doble labio) | Sellado suave sobre la curvatura del huevo sin dañar la cáscara |
| **Acople mecánico** | Platina en `L` de aluminio en el collarín de `J4` + extensor de bronce y racor rápido ([`CAD/`](./CAD/)) | Fijación rígida del efector (`Tool 1`) con desplazamiento lateral |
| **Generador de vacío** | Eyector neumático tipo **Venturi** en línea | Genera presión negativa hacia la ventosa a partir de aire comprimido |
| **Electroválvula** | `5/2` monoestable (operando como `3/2` con tapón de bronce y silenciadores); bobina **`DC 24 V · 4.0 W · 160 mA · IP65`** | Conmuta el suministro de aire al Venturi mediante `DO_09` |
| **Regulador y tubería** | Regulador de presión con manómetro + manguera PU azul `Ø6 mm` y racores rápidos | Control de presión de trabajo y conducción flexible |

<!-- TODO (Compañero/IA): Agregar aquí los valores de Tool 1 (X, Y, Z, U) cuando los saquen de Tools en Robot Manager:
- **Calibración `Tool 1`:** `X = ... mm, Y = ... mm, Z = ... mm, U = ...°`.
-->

### 6.2 Montaje físico y circuito neumático

| Detalle del gripper en `J4` | Electroválvula `24 VDC` y Venturi |
|:---:|:---:|
| <img src="./Resultados/gripper_ventosa_detalle.jpg" alt="Detalle del gripper neumático en el eje J4" width="350"> | <img src="./Resultados/electrovalvula_venturi_detalle.jpg" alt="Electroválvula 24 VDC y eyector Venturi" width="350"> |
| *Figura 6.1: Ventosa de fuelle, platina en `L`, acople de bronce y manguera PU en `J4`.* | *Figura 6.2: Electroválvula `24 VDC / 4.0 W / 160 mA` y eyector Venturi.* |

<div align="center">
  <img src="./Resultados/circuito_neumatico_completo.jpg" alt="Circuito neumático completo bajo la mesa" width="430"><br>
  <em>Figura 6.3: Circuito neumático completo (regulador con manómetro, electroválvula, Venturi y cableado).</em>
</div><br>

<!-- TODO (Compañero/IA): Subir el diagrama esquemático neumático/E-S en Planos/esquema_gripper_neumatico.png y descomentar:
<div align="center">
  <img src="./Planos/esquema_gripper_neumatico.png" alt="Diagrama esquemático del gripper neumático" width="520"><br>
  <em>Figura 6.4: Diagrama esquemático neumático y conexión de E/S digitales del gripper por vacío.</em>
</div><br>
-->

### 6.3 Configuración de E/S digitales ([`IOLabels.dat`](./SPEL/Junior_01/IOLabels.dat))

| Etiqueta | Tipo | Bit | Elemento conectado | Comando en [`lab03.prg`](./SPEL/lab03.prg) |
|---|:---:|:---:|---|---|
| **`DO_09`** | `DO` | `9` | Electroválvula `24 VDC` (suministro al Venturi) | `On 9` (sujetar) · `Off 9` (soltar) |
| **`DI_09`** | `DI` | `9` | Confirmación de estado de agarre/válvula | `Wait Sw(9) = On, 1.5` · `Wait Sw(9) = Off, 1.5` (`+ Wait 0.25 s`) |

---

## 7. Plano de planta, patrón de caballo y programación en SPEL+

### 7.1 Parametrización de la cubeta 6×5 ([`robot1.pts`](./SPEL/Junior_01/robot1.pts))

La cubeta de **30 posiciones (`6×5`)** se define mediante `Pallet 1, P0, P1, P2, 6, 5` en configuración de brazo izquierdo (`/L`, $U = 50^\circ$), con separación uniforme de **`48 mm × 48 mm`** (`240 mm × 192 mm` entre centros de esquinas), altura de agarre `Pallet(1, k) +Z(40)` y plano seguro **`LimZ 0`**:

| Punto | Etiqueta | `X [mm]` | `Y [mm]` | `Z [mm]` | `U [°]` | Rol en `Pallet 1` |
|:---:|---|:---:|:---:|:---:|:---:|---|
| **`P0`** | `Origen` | `-100.0` | `200.0` | `-150.0` | `50.0` | Casilla `1` (origen de la matriz) |
| **`P1`** | `PointX` | `140.0` | `200.0` | `-150.0` | `50.0` | Casilla `6` (extremo eje $X$, 6 columnas) |
| **`P2`** | `PointY` | `-100.0` | `392.0` | `-150.0` | `50.0` | Casilla `25` (extremo eje $Y$, 5 filas) |

> [!NOTE]
> **Calibración en planta:** `P0`, `P1` y `P2` son referencias base que no permanecen fijas de forma absoluta; en el laboratorio se recalibran `Home` y estas tres esquinas sobre la cubeta física con `Jog & Teach`. Al conservarse constantes las distancias relativas (`48 mm × 48 mm`), `Pallet 1` recalcula automáticamente las 30 posiciones dentro del espacio de trabajo efectivo.

### Plano de planta de la estación

El plano de planta y distribución espacial del **EPSON T3-401S** frente a la cubeta `6×5` (con cotas generales en milímetros) corresponde al siguiente esquema técnico ([`Planos/Plano_planta.pdf`](./Planos/Plano_planta.pdf)):

<div align="center">
  <img src="./Planos/Plano_planta.jpg" alt="Plano de planta de la estación EPSON T3-401S y cubeta 6x5" width="540"><br>
  <em>Figura 7.1: Plano de planta y vista lateral acotada del manipulador EPSON T3-401S y la cubeta de 30 posiciones.</em>
</div><br>



### 7.2 Rutina alternada con patrón de caballo de ajedrez

En [`SPEL/lab03.prg`](./SPEL/lab03.prg), **Huevo 1** inicia en la esquina inferior izquierda (`casilla 25`) y **Huevo 2** en la esquina superior derecha (`casilla 6`). Durante **29 pasos alternados** (`Huevo 1 → Huevo 2`), ambos realizan únicamente saltos válidos de caballo (`±2, ±1`), cubriendo las **30 posiciones únicas sin colisiones**:

| Paso (`i`) | `0` | `1` | `2` | `3` | `4` | `5` | `6` | `7` | `8` | `9` | `10` | `11` | `12` | `13` | `14` |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Huevo 1 (`rutaH1`)** | `25` | `14` | `1` | `9` | `5` | `18` | `29` | `21` | `13` | `2` | `10` | `6` | `17` | `30` | `22` |
| **Huevo 2 (`rutaH2`)** | `6` | `17` | `30` | `22` | `26` | `13` | `2` | `10` | `18` | `29` | `21` | `25` | `14` | `1` | `9` |

| Paso (`i`) | `15` | `16` | `17` | `18` | `19` | `20` | `21` | `22` | `23` | `24` | `25` | `26` | `27` | `28` | `29` |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Huevo 1 (`rutaH1`)** | `26` | `15` | `7` | `20` | `28` | `24` | `11` | `3` | `16` | `8` | `19` | `27` | `23` | `12` | `4` |
| **Huevo 2 (`rutaH2`)** | `5` | `16` | `24` | `11` | `3` | `7` | `20` | `28` | `15` | `23` | `12` | `4` | `8` | `19` | `27` |

### 7.3 Diagrama de flujo (`lab03.prg`)

```mermaid
flowchart TD
    Start(["Inicio: main()"]) --> Init["Motor On · Power Low · Speed 35 · Accel 35,35<br>Tool 1 · Home · LimZ 0"]
    Init --> Setup["Call InitRutas · Pallet 1, P0, P1, P2, 6, 5<br>posH1 = 25 · posH2 = 6"]
    Setup --> Loop{"For i = 1 To 29"}
    Loop -- "Sí" --> H1["Turno Huevo 1:<br>Jump Pallet(1, posH1)+Z(40) -> AgarrarHuevo (On 9)<br>Jump Pallet(1, rutaH1(i))+Z(40) -> SoltarHuevo (Off 9)<br>posH1 = rutaH1(i)"]
    H1 --> H2["Turno Huevo 2:<br>Jump Pallet(1, posH2)+Z(40) -> AgarrarHuevo (On 9)<br>Jump Pallet(1, rutaH2(i))+Z(40) -> SoltarHuevo (Off 9)<br>posH2 = rutaH2(i)"]
    H2 --> Loop
    Loop -- "Fin" --> EndHome["Home · Fin"]
```

### 7.4 Anexos del proyecto EPSON RC+ ([`SPEL/`](./SPEL/))

- [`SPEL/lab03.prg`](./SPEL/lab03.prg): código SPEL+ principal (`main`, `AgarrarHuevo`, `SoltarHuevo`, `InitRutas`).
- [`SPEL/Junior_01/`](./SPEL/Junior_01/): proyecto completo (`Junior_01.sprj`, `robot1.pts`, `IOLabels.dat`, `UserErrors.dat`).

```vb
Function main
    Motor On : Power Low : Speed 35 : Accel 35, 35
    Tool 1 : Home : LimZ 0
    Call InitRutas
    Pallet 1, P0, P1, P2, 6, 5
    Integer posH1, posH2, i
    posH1 = rutaH1(0) : posH2 = rutaH2(0)

    For i = 1 To 29
        Jump Pallet(1, posH1) +Z(40) : Call AgarrarHuevo
        Jump Pallet(1, rutaH1(i)) +Z(40) : Call SoltarHuevo
        posH1 = rutaH1(i)

        Jump Pallet(1, posH2) +Z(40) : Call AgarrarHuevo
        Jump Pallet(1, rutaH2(i)) +Z(40) : Call SoltarHuevo
        posH2 = rutaH2(i)
    Next
    Home
Fend
```

---

## 8. Resultados, evidencias y videos demostrativos

### 8.1 Evidencias de la implementación en LabSIR

| Estación EPSON T3-401S y cubeta `6×5` | Aproximación frontal sobre los huevos |
|:---:|:---:|
| <img src="./Resultados/celda_epson_cubeta_huevos.jpg" alt="Estación física del EPSON T3-401S con cubeta y huevos" width="370"> | <img src="./Resultados/epson_gripper_cubeta_frontal.jpg" alt="Vista frontal del gripper descendiendo sobre la cubeta" width="330"> |
| *Figura 8.1: EPSON T3-401S energizado en LabSIR sobre la cubeta de 30 posiciones con ambos huevos.* | *Figura 8.2: Vista frontal del eje `J3` y la ventosa posicionándose sobre un huevo.* |

<div align="center">
  <img src="./Resultados/gabinete_control_celda.jpg" alt="Gabinete de mando de la celda EPSON T3-401S" width="350"><br>
  <em>Figura 8.3: Gabinete de mando y seguridad de la celda en LabSIR (seccionador, pilotos SCARA/SERVO y cableado E/S).</em>
</div><br>

<!-- TODO (Compañero/IA): Subir captura de simulación 3D en Resultados/simulacion_epson_rc.png y descomentar:
<div align="center">
  <img src="./Resultados/simulacion_epson_rc.png" alt="Simulación 3D en EPSON RC+" width="520"><br>
  <em>Figura 8.4: Simulación 3D de la rutina de doble caballo alternado en EPSON RC+.</em>
</div><br>
-->

<!-- TODO (Compañero/IA): Reemplazar VIDEO_ID_1 y VIDEO_ID_2 con los enlaces reales de YouTube (ambos con intro oficial LabSIR) y descomentar:
### 8.2 Videos demostrativos (Intro oficial LabSIR)

#### Video 1 — Simulación en EPSON RC+ y ejecución física en EPSON T3-401S
<div align="center">

[![Video Simulación y Ejecución Lab 3 - EPSON T3-401S](https://img.youtube.com/vi/VIDEO_ID_1/maxresdefault.jpg)](https://www.youtube.com/watch?v=VIDEO_ID_1)

*Haz clic en la imagen para ver en YouTube* · [https://www.youtube.com/watch?v=VIDEO_ID_1](https://www.youtube.com/watch?v=VIDEO_ID_1)

</div>

#### Video 2 — Demostración del gripper neumático levantando un huevo
<div align="center">

[![Video Gripper Neumático Lab 3 - EPSON T3-401S](https://img.youtube.com/vi/VIDEO_ID_2/maxresdefault.jpg)](https://www.youtube.com/watch?v=VIDEO_ID_2)

*Haz clic en la imagen para ver en YouTube* · [https://www.youtube.com/watch?v=VIDEO_ID_2](https://www.youtube.com/watch?v=VIDEO_ID_2)

</div>
-->

---

## 9. Aprendizajes, dificultades y conclusiones

### Aprendizajes clave
- **Programación SCARA en SPEL+:** Aprovechamiento de `Jump`, `LimZ` y `Pallet` para tareas *pick & place* repetitivas sobre matrices sin recalcular manualmente cada punto.
- **Integración neumática por E/S digitales:** Coordinación entre electroválvula `24 VDC`, eyector Venturi y señales `DO_09` / `DI_09` para manipular objetos frágiles.
- **Trayectorias con restricciones:** Diseño y validación de un recorrido alternado de dos caballos sin colisiones cubriendo las 30 celdas de la cubeta `6×5`.

### Dificultades y soluciones
- **Tolerancias mecánicas y pérdida ocasional de agarre:** Debido a la flexibilidad y tolerancias geométricas propias de la cubeta de cartón, ligeras variaciones en el asentamiento de los huevos y tolerancias de calibración acumulada, en algunos ciclos se presenta una pequeña desalineación entre la ventosa y el huevo que impide sellar el vacío (como se observa en el video). Se mitigó fijando firmemente la cubeta, usando una ventosa de fuelle en silicona y recalibrando `Home` junto con `P0`, `P1` y `P2` directamente en el laboratorio.
- **Desfase de herramienta (`Tool 1`) y despeje vertical:** Al desplazar lateralmente la ventosa mediante la platina en `L`, se compensó el offset en `Tool 1` y se operó en `Power Low` (`Speed 35`, `LimZ 0`, `+Z(40)`) para evitar impactos contra la cubeta.

### Conclusiones
- El **EPSON T3-401S** es la plataforma más compacta y precisa (`±0.02 mm`) de las tres evaluadas para *pick & place* planar, destacando por su controlador integrado y la simplicidad de `SPEL+`.
- Parametrizar la cubeta con `Pallet 1, P0, P1, P2, 6, 5` desacopla la lógica del patrón de caballo de la ubicación física de la cubeta, agilizando la recalibración en planta.
- En manipulación por vacío de piezas frágiles, la repetibilidad final depende tanto del control neumático como de la fijación rígida del porta-piezas y la alineación fina del efector.

---

## 10. Referencias
- Universidad Nacional de Colombia — Robótica (2026-II). *Guía Laboratorio No. 03 — Análisis y Operación del Manipulador EPSON T3-401S*.
- Seiko Epson Corporation. *EPSON T-Series Manipulator Manual (T3-401S)*, *EPSON RC+ 7.0 User's Guide* y *SPEL+ Language Reference*.
- Yaskawa Motoman. *Controlador DX100 / Manipulador Motoman MH6 — Referencia técnica*.
- ABB Robotics (2020). *Product specification — IRB 140-6/0.8* (Doc. 3HAC041346-001, Rev. Q).
