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

En esta práctica se analiza, programa y opera el manipulador industrial SCARA **EPSON T3-401S** en el laboratorio **LabSIR** de la Universidad Nacional de Colombia, contrastando sus capacidades técnicas, cinemática y entorno de desarrollo (**EPSON RC+ 7.0** con lenguaje **SPEL+**) frente a los manipuladores antropomórficos de 6 grados de libertad trabajados previamente (**ABB IRB 140** en el Laboratorio 1 y **Yaskawa Motoman MH6** en el Laboratorio 2).

El desarrollo integra el estudio operativo del manipulador (configuración `Home`, operación manual en modos articular y cartesiano, y niveles de velocidad), el diseño e integración de un **gripper neumático por vacío** comandado a través de las entradas y salidas digitales del robot, y la programación, simulación y ejecución física de una trayectoria que manipula **dos huevos** de manera alternada sobre todas las posiciones de una **cubeta de 30 posiciones (6×5)** siguiendo exclusivamente el **patrón de movimiento del caballo en el ajedrez**.

### Objetivos y resultados de aprendizaje
- Comprender y comparar las características técnicas del manipulador **EPSON T3-401S** frente al **Yaskawa Motoman MH6** y el **ABB IRB 140**.
- Identificar y describir las configuraciones iniciales del **EPSON T3-401S**, incluyendo la definición y secuencia de retorno de la posición de **`Home`**.
- Realizar movimientos manuales en distintos modos de operación (**articulaciones** y **cartesiano**: traslaciones en $X, Y, Z$ y rotación en $U$) y gestionar los **niveles de velocidad manual**.
- Comprender las aplicaciones principales de **EPSON RC+ 7.0**, su comunicación con el manipulador y los tipos de trayectorias disponibles en **SPEL+**.
- Comparar y analizar las diferencias entre **EPSON RC+ 7.0**, **RoboDK** y **RobotStudio**.
- Diseñar un **gripper neumático por vacío** comandado mediante E/S digitales capaz de levantar y depositar un huevo de forma segura y estable.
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

| Característica | EPSON T3-401S | Yaskawa Motoman MH6 | ABB IRB 140 (`IRB 140-6/0.8`) |
|---|---|---|---|
| **Fabricante** | Epson | Yaskawa Motoman | ABB Robotics |
| **Arquitectura / Tipo** | SCARA (*All-in-One*) | Antropomórfico (Articulado) | Antropomórfico (Articulado) |
| **Grados de libertad** | `4` (`J1`, `J2` rotacionales; `J3` prismático $Z$; `J4` rotación $U$) | `6` (`S`, `L`, `U`, `R`, `B`, `T`) | `6` (`J1`–`J6`) |
| **Controlador** | Integrado en la base (*built-in*, alimentación AC 100–240 V) | Externo **DX100** (Teach Pendant 6.5") | Externo **IRC5** (RobotWare, FlexPendant) |
| **Carga máxima (Payload)** | `3 kg` máx. (`1 kg` nominal) | `6 kg` | `6 kg` |
| **Alcance máximo** | `400 mm` horizontal (`J1: 225 mm` + `J2: 175 mm`) · `150 mm` carrera en $Z$ | `1422 mm` horizontal / `2486 mm` vertical | `810 mm` horizontal / `1243 mm` vertical |
| **Repetibilidad** | `±0.02 mm` (`J1, J2, J3`) · `±0.02°` (`J4`) | `±0.08 mm` | `0.03 mm` (ISO 9283; `RT = 0.08 mm`) |
| **Velocidad máxima / Ciclo** | `J1+J2: 3700 mm/s` · `J3: 1000 mm/s` · `J4: 2600 °/s` · Ciclo estándar `0.54 s` | `S: 220`, `L: 200`, `U: 220`, `R: 410`, `B: 410`, `T: 610 °/s` | `J1: 200`, `J2: 200`, `J3: 260`, `J4: 360`, `J5: 360`, `J6: 450 °/s` |
| **Masa del manipulador** | `16 kg` (sin cables) | `~130 kg` | `98 kg` (sin cables) |
| **Sistema de encoders** | Absolutos sin batería (*battery-free*) | Absolutos con respaldo de batería | Absolutos con respaldo de batería |
| **Opciones de montaje** | Mesa (*Tabletop*) | Piso, pared o techo | Piso, invertido o pared en cualquier ángulo |
| **Grado de protección (IP)** | Estándar interior / ambiente limpio (`IP20` equivalente) | `IP54` (cuerpo) / `IP67` (muñeca) | `IP67` integral (opciones Foundry Plus 2 / Clean Room) |
| **E/S y neumática integrada** | `18 DI / 12 DO` usuario · `6 DI / 4 DO` mano · líneas neumáticas `2×Ø6 mm`, `1×Ø4 mm` | E/S en gabinete DX100 y opción en brazo | Módulos IRC5 (p. ej. DSQC 652) |
| **Software y lenguaje** | **EPSON RC+ 7.0** (`SPEL+`) | **RoboDK** / MotoSim (`INFORM` / Python API) | **RobotStudio** (`RAPID`) |
| **Comunicación con PC** | USB directo / Ethernet | Ethernet (`MotomanHSE`) | Ethernet / Puerto de servicio |
| **Aplicaciones típicas** | *Pick & place* de alta velocidad, ensamblaje electrónico, dosificación, empaque liviano | Manipulación en celdas amplias, alimentación de máquinas, soldadura, paletizado | Manipulación flexible, ensamblaje, pegado/dispensado, ambientes exigentes |

**Análisis comparativo:**
- **Precisión y velocidad en plano horizontal:** Aunque el **EPSON T3-401S** cuenta con menor carga (`3 kg`) y menor alcance (`400 mm`) que los articulados de 6 GDL, su arquitectura **SCARA** le confiere alta rigidez vertical, la mejor repetibilidad lineal del grupo (`±0.02 mm`) y ciclos *pick & place* muy rápidos (`0.54 s`).
- **Compacidad e integración:** Al integrar el controlador dentro de su propia base (`16 kg` en total) y operar con alimentación monofásica estándar `100–240 VAC`, reduce notablemente el espacio en planta respecto al **Motoman MH6** y al **ABB IRB 140**, que requieren gabinetes externos dedicados (`DX100` e `IRC5`).
- **Libertad de orientación 3D:** Frente a tareas que exigen inclinar la herramienta en 3D (rotaciones `Rx`, `Ry` o contornos no planos), el **IRB 140** y el **MH6** (6 GDL) son indispensables; en cambio, para operaciones verticales repetitivas sobre un plano de trabajo (como manipular objetos en una matriz o cubeta), el SCARA **T3-401S** ofrece una solución más eficiente, económica y directa.

---

## 3. Configuraciones iniciales del EPSON T3-401S (`Home`)

El manipulador **EPSON T3-401S** incorpora **encoders absolutos sin batería**, por lo que conserva la referencia angular/lineal de cada articulación tras apagados y reinicios sin requerir búsqueda mecánica de origen (*homing* con finales de carrera) en cada encendido.

A diferencia de los robots articulados que suelen emplear posturas predefinidas como `Home1`/`Home2` en el controlador DX100, en **EPSON RC+ 7.0** la posición **`Home`** es una **postura de reposo y referencia definida por el usuario** dentro del espacio de trabajo seguro del robot, a la cual se retorna mediante la instrucción `Home` en SPEL+.

### Definición de la posición `Home` y orden seguro de retorno (`HomeSet` y `Hordr`)

En EPSON RC+ 7.0 existen dos parámetros fundamentales que definen el comportamiento de `Home` (configurables gráficamente desde `Tools → Robot Manager → Home Config` o mediante comandos SPEL+ en la ventana *Command*):

1. **`HomeSet` (Coordenadas de `Home`):** Registra la posición en pulsos de encoder de cada articulación (`J1, J2, J3, J4`) que constituye la postura `Home` del robot:
   ```spel
   HomeSet Pls(1), Pls(2), Pls(3), Pls(4)
   ```
   *(Si se intenta ejecutar `Home` sin haber configurado previamente `HomeSet`, el controlador genera una alarma).*
2. **`Hordr` (Orden de retorno a `Home`):** Define la secuencia temporal en la que las articulaciones regresan a `Home` para prevenir colisiones con la cubeta o el utillaje. En un robot SCARA, la buena práctica exige **retraer primero el eje vertical `J3` ($Z$)** a su posición superior segura antes de girar los brazos horizontales `J1`, `J2` y la muñeca `J4`:
   ```spel
   Hordr 4, 3, 8, 0   ' Paso 1: J3 (bit 4) -> Paso 2: J1+J2 (bits 1+2=3) -> Paso 3: J4 (bit 8)
   ```

> [!NOTE]
> No debe confundirse `HomeSet` (posición de parqueo/inicio definida por el usuario) con la calibración de origen mecánico de fábrica (`Hofs`), que establece el cero absoluto de los encoders y solo se modifica durante mantenimiento de motores/encoders.

### Posición de cada articulación en `Home`

| Articulación | Tipo de movimiento | Rango nominal | Posición `Home` de referencia (típica / LabSIR) | Observación geométrica |
|:---:|---|:---:|:---:|---|
| **`J1`** | Rotación brazo 1 (hombro) | `±132°` | `0°` *(verificar pulsos en LabSIR)* | Brazo primario alineado con el eje $+X$ del marco base (`World`) |
| **`J2`** | Rotación brazo 2 (codo) | `±141°` | `0°` *(verificar pulsos en LabSIR)* | Brazo secundario alineado con `J1` (o recogido según despeje de la celda) |
| **`J3`** | Traslación vertical (eje $Z$) | `0` a `-150 mm` | `0 mm` (retracción máxima superior) | Herramienta completamente elevada para despeje seguro sobre la cubeta |
| **`J4`** | Rotación herramienta (eje $U$) | `±360°` | `0°` *(verificar pulsos en LabSIR)* | Efector alineado en orientación neutra de referencia |

> *[Actualizar los valores exactos de pulsos/coordenadas de `Home Config` capturados en el EPSON T3-401S del LabSIR e insertar la captura `Resultados/home_config_epson.png`.]*

<!--
<div align="center">
  <img src="./Resultados/home_config_epson.png" alt="Configuración Home en EPSON RC+ 7.0" width="520"><br>
  <em>Figura 3.1: Pestaña Home Config en Robot Manager de EPSON RC+ 7.0 mostrando HomeSet y Hordr del EPSON T3-401S.</em>
</div><br>
-->

---

## 4. Operación manual del manipulador EPSON T3-401S y niveles de velocidad

En el **EPSON T3-401S**, al ser un robot con controlador integrado orientado a programación desde PC, el movimiento manual (*jogging*) se realiza principalmente desde el panel **`Jog & Teach`** dentro de **`Tools → Robot Manager`** en **EPSON RC+ 7.0** (también puede emplearse un Teach Pendant opcional `TP2`/`TP3` si la celda dispone de uno).

### 4.1 Procedimiento para activar motores y cambiar entre modos de operación manual

1. Verificar que el pulsador de **Parada de Emergencia (`E-Stop`)** esté liberado y que el área de trabajo de `400 mm` de radio se encuentre despejada.
2. En **EPSON RC+ 7.0**, confirmar en la barra superior que el enlace de comunicación esté activo con el controlador (virtual o USB físico del T3-401S).
3. Abrir **`Tools → Robot Manager`** (o presionar el ícono de *Robot Manager* en la barra de herramientas).
4. En la pestaña **`Control Panel`**, activar **`Motor On`** y verificar que el nivel de potencia esté en **`Power Low`** para maniobras manuales seguras (velocidad limitada por debajo de `250 mm/s` y baja rigidez de servo ante colisiones).
5. Cambiar a la pestaña **`Jog & Teach`** y desplegar el selector **`Mode`** para elegir el sistema de coordenadas manual:
   - **`Joint` (Articular):** Control independiente de cada eje (`J1`, `J2`, `J3`, `J4`).
   - **`World` (Cartesiano global):** Traslaciones lineales del TCP en $X, Y, Z$ y rotación en $U$ respecto al origen base del robot.
   - **`Tool` (Herramienta):** Movimiento cartesiano referido al sistema de coordenadas del efector final activo.
   - **`Local` (Marco local):** Movimiento cartesiano respecto a un sistema de coordenadas personalizado (por ejemplo, alineado con los bordes de la cubeta 6×5).

### 4.2 Traslaciones, rotaciones en los ejes $X, Y, Z$ y teclas/controles utilizados

Al ser un manipulador SCARA de 4 GDL, las traslaciones cartesianas se realizan sobre los tres ejes ortogonales **$X, Y, Z$**, mientras que la rotación disponible del efector final corresponde exclusivamente al eje **$U$** (rotación alrededor de $Z$, ya que el eje del efector permanece siempre vertical sin grados de libertad independientes en $R_x$ ni $R_y$).

| Modo en `Jog & Teach` | Eje / Articulación | Botones en interfaz `Jog & Teach` | Efecto físico sobre el EPSON T3-401S |
|:---:|:---:|:---:|---|
| **`Joint`** | `J1` (Hombro) | `J1-` / `J1+` | Giro independiente del primer eslabón (`±132°`) |
| **`Joint`** | `J2` (Codo) | `J2-` / `J2+` | Giro independiente del segundo eslabón (`±141°`) |
| **`Joint`** | `J3` (Eje vertical) | `J3-` / `J3+` | Descenso / ascenso vertical de la caña (`150 mm` de carrera) |
| **`Joint`** | `J4` (Muñeca) | `J4-` / `J4+` | Giro del eje terminal (`±360°`) |
| **`World` / `Local` / `Tool`** | Eje `X` | `-X` / `+X` | Traslación lineal cartesiana del TCP a lo largo de $X$ |
| **`World` / `Local` / `Tool`** | Eje `Y` | `-Y` / `+Y` | Traslación lineal cartesiana del TCP a lo largo de $Y$ |
| **`World` / `Local` / `Tool`** | Eje `Z` | `-Z` / `+Z` | Traslación lineal vertical del TCP a lo largo de $Z$ |
| **`World` / `Local` / `Tool`** | Eje `U` (Rotación en $Z$) | `-U` / `+U` | Rotación del efector final alrededor del eje vertical $Z$ manteniendo $(X, Y, Z)$ |

> [!TIP]
> Desde la ventana `Jog & Teach`, también es posible habilitar la opción **Jog con teclado** o el selector de **paso (`Step`)** para realizar aproximaciones milimétricas al centro exacto de cada alveolo de la cubeta de huevos y guardar el punto directamente con el botón **`Teach`**.

### 4.3 Niveles de velocidad para movimiento manual y visualización en pantalla

El control de velocidad manual en **EPSON RC+ 7.0** combina tres controles visibles dentro de **`Robot Manager`** y la **barra de estado inferior** de la interfaz:

- **¿Cómo se realiza el cambio entre niveles de velocidad?**
  1. **Selector `Speed` en `Jog & Teach` (`Low` / `High` o `Slow` / `Fast`):** Permite alternar directamente entre velocidad manual lenta y rápida al accionar los botones de *jog*.
  2. **Modo de desplazamiento (`Jog Distance`):** Se selecciona entre movimiento **`Continuous`** (el robot se mueve mientras se mantiene presionado el botón) y movimiento por pasos discretos **`Step`** (`Long`, `Medium`, `Short` o valor personalizado en `mm`/`°`) para ajuste fino.
  3. **Nivel de potencia (`Power Low` / `Power High`):** Desde `Control Panel` (o mediante comandos `Power Low` / `Power High`), el modo `Power Low` restringe automáticamente la velocidad máxima por seguridad (`< 250 mm/s`), mientras que `Power High` habilita el 100 % de la dinámica nominal.

- **¿Cómo se identifica en la pantalla el nivel establecido?**
  1. En el panel **`Jog & Teach`**, el selector desplegable **`Speed`** y los botones/opciones de **`Step` / `Continuous`** resaltan activamente el nivel configurado en tiempo real.
  2. En la **barra de estado inferior** de EPSON RC+ 7.0 (y en `Control Panel`), los indicadores luminosos de estado muestran de forma permanente el estado de los motores (**`Motors: On/Off`**), el régimen de potencia (**`Power: Low / High`**) y las coordenadas actuales `(X, Y, Z, U)` o articulares `(J1, J2, J3, J4)`.

| Control / Nivel | Opciones disponibles | Indicador en pantalla | Uso recomendado |
|---|---|---|---|
| **`Jog Speed`** | `Low` (`Slow`) / `High` (`Fast`) | Selector `Speed` en `Jog & Teach` | `Low` para acercamiento a la cubeta; `High` para traslados en zona despejada |
| **`Jog Distance`** | `Continuous` · `Long` (~10 mm/°) · `Medium` (~1 mm/°) · `Short` (~0.1 mm/°) | Casillas/desplegable `Step` en `Jog & Teach` | `Continuous` para recorridos largos; `Short`/`Medium` para centrar la ventosa sobre el huevo |
| **Potencia (`Power`)** | `Low` (< 250 mm/s) / `High` (nominal) | Indicador `Power Low` / `Power High` en `Control Panel` y barra de estado | Mantener siempre `Power Low` durante pruebas manuales y enseñanza de puntos |

> *[Insertar captura real del panel `Jog & Teach` y barra de estado en `Resultados/jog_and_teach_velocidad.png`.]*

<!--
<div align="center">
  <img src="./Resultados/jog_and_teach_velocidad.png" alt="Panel Jog and Teach y niveles de velocidad en EPSON RC+ 7.0" width="540"><br>
  <em>Figura 4.1: Interfaz Jog & Teach en EPSON RC+ 7.0 mostrando modo de coordenadas, velocidad manual, paso y estado de potencia.</em>
</div><br>
-->

---

## 5. Software EPSON RC+ 7.0, tipos de trayectorias y comparación con RoboDK y RobotStudio

### 5.1 Aplicaciones principales y qué hace EPSON RC+ 7.0 para mover el manipulador

**EPSON RC+ 7.0** es el entorno integrado de desarrollo (IDE), simulación y control oficial de Epson para su línea de robots SCARA y de 6 ejes. Sus principales aplicaciones incluyen:
- **Desarrollo y depuración en SPEL+:** Editor estructurado con sintaxis tipo BASIC, soporte multitarea (`Xqt`), manejo de matrices/puntos y consola de comandos en vivo (*Command Window*).
- **Simulador 3D integrado:** Entorno virtual con controlador emulado que permite validar trayectorias, colisiones, alcance del brazo y tiempos de ciclo antes de descargar al manipulador físico.
- **Gestión del robot (`Robot Manager`):** Enseñanza de puntos (`Jog & Teach`), definición de `Home`, marcos locales (`Local`), herramientas (`Tool`), zonas de seguridad (`Box`/`Plane`) y diagnósticos.
- **Monitoreo de E/S digitales (`I/O Monitor` & `I/O Label Editor`):** Asignación de etiquetas simbólicas (`IOLabels.dat`), forzado y verificación en tiempo real de entradas y salidas digitales para periféricos como válvulas neumáticas y sensores.
- **Integración avanzada:** Soporte para visión artificial (*Vision Guide*), fuerza (*Force Guide*) y construcción de interfaces HMI (*GUI Builder*).

**¿Qué hace EPSON RC+ 7.0 para mover el manipulador?**  
Cuando se ejecuta una rutina en **SPEL+**, EPSON RC+ 7.0 compila el proyecto en código objeto ejecutable por el controlador (virtual o real). Para cada instrucción de movimiento (`Go`, `Move`, `Jump`, `Arc`), el controlador:
1. Resuelve la **cinemática inversa** del SCARA a partir de las coordenadas objetivo `(X, Y, Z, U)`, considerando la orientación de codo (**`Lefty`** o **`Righty`**) y el marco activo (`World`/`Local`/`Tool`).
2. Valida los límites articulares, la restricción de altura segura **`LimZ`** y los parámetros dinámicos configurados (`Speed`, `Accel`, `SpeedS`, `AccelS`, `Power`).
3. Genera la **interpolación de trayectoria** punto a punto (PTP) o continua (CP) en tiempo real y envía las referencias de posición/velocidad a los lazos cerrados de los servomotores de `J1`–`J4`, supervisando permanentemente el error de seguimiento y las señales de seguridad.

### 5.2 Comunicación entre EPSON RC+ 7.0 y el manipulador EPSON T3-401S

Debido a que el **EPSON T3-401S** incorpora el controlador dentro de su propia base (*all-in-one*), la comunicación se establece directamente entre el PC con EPSON RC+ 7.0 y el cuerpo del robot:
- **Conexión principal por USB:** Se conecta un cable USB desde el computador al puerto USB de desarrollo ubicado en la base del manipulador (empleando el controlador USB instalado junto con EPSON RC+ 7.0).
- **Conexión alternativa por Ethernet:** El robot también dispone de puerto Ethernet (TCP/IP) para conexión en red o integración con PLC/PC externos.
- **Gestión de enlace en RC+ 7.0:** Desde el selector de conexiones en la barra superior de EPSON RC+ 7.0 (`Setup → PC to Controller Communications`), el usuario alterna entre el **controlador virtual** (simulación offline) y la conexión **`USB`** hacia el robot físico, sincronizando el proyecto compilado (`.prg`, `.pts`, `IOLabels.dat`) para ejecución supervisada o autónoma.

### 5.3 Tipos de trayectorias en EPSON RC+ 7.0 y comparación con RoboDK y RobotStudio

| Instrucción SPEL+ (EPSON RC+ 7.0) | Tipo de interpolación | Descripción del movimiento | Equivalente en RoboDK | Equivalente en RobotStudio (RAPID) |
|---|---|---|---|---|
| **`Go`** | Articular (PTP) | Desplazamiento punto a punto interpolando las articulaciones de forma rápida sin garantizar línea recta en el TCP; controlada por `Speed` / `Accel` (%) | `MoveJ` | `MoveJ` |
| **`Move`** | Lineal (CP) | Desplazamiento del TCP en **línea recta** exacta entre origen y destino manteniendo trayectoria cartesiana; controlada por `SpeedS` / `AccelS` (`mm/s`) | `MoveL` | `MoveL` |
| **`Jump`** | Arco / Compuerta SCARA (PTP + Z) | Instrucción característica de SCARA: sube el eje $Z$ hasta la altura segura `LimZ` (con perfil `Arch`), se traslada horizontalmente en PTP sobre el objetivo y desciende verticalmente al punto destino | Secuencia manual (`MoveL` subida + `MoveJ` + `MoveL` bajada) | Secuencia manual con `Offs()` + `MoveL`/`MoveJ` |
| **`Arc` / `Arc3`** | Circular (CP) | Interpolación circular del TCP pasando por un punto intermedio hacia un punto destino (en plano XY con `Arc`, o en 3D con `Arc3`) | `MoveC` | `MoveC` |
| **`TGo` / `TMove` / `BMove`** | Relativa (Tool / Base) | Movimientos incrementales en coordenadas de herramienta (`Tool`) o base (`Base`), muy útiles para aproximaciones y retracciones verticales finas | `RelTool` / transformaciones de matriz en Python | `RelTool()` / `Offs()` |

### 5.4 Análisis comparativo: EPSON RC+ 7.0 vs. RoboDK vs. RobotStudio

| Criterio | EPSON RC+ 7.0 | RoboDK | RobotStudio |
|---|---|---|---|
| **Fabricantes soportados** | Exclusivo para manipuladores **EPSON** (SCARA y 6 ejes) | **Multi-marca** (Yaskawa/Motoman, ABB, KUKA, FANUC, UR, Epson, etc.) | Exclusivo para manipuladores **ABB** |
| **Lenguaje / API** | **SPEL+** (sintaxis tipo BASIC, multitarea nativa) | Python API (`robodk`), C#, C++, MATLAB + postprocesadores | **RAPID** (lenguaje industrial nativo de ABB) |
| **Fidelidad del controlador** | Alta: emula el controlador real de EPSON (tiempos, `LimZ`, `Arch`, E/S digitales y lógica SPEL+) | Media: resuelve cinemática y trayectorias por driver/postprocesador sin emular el firmware completo del controlador | Muy alta: ejecuta el controlador virtual **IRC5** real (tiempos de ciclo exactos, Smart Components y E/S reales) |
| **Comunicación con robot real** | Directa por **USB** o Ethernet desde el mismo IDE | Control online (*Run on Robot* por Ethernet, p. ej. `MotomanHSE`) o descarga de postprocesado | Conexión en línea Ethernet al IRC5 y despliegue offline de módulos RAPID |
| **Ventajas principales** | Curva de aprendizaje ágil, instrucción nativa `Jump` ideal para *pick & place*, I/O Monitor directo y excelente integración con SCARA | Versatilidad multi-marca, integración inmediata con Python y generación algorítmica de trayectorias | Máxima fidelidad industrial para celdas complejas ABB con periféricos, bandas y E/S físicas |
| **Limitaciones** | Ecosistema cerrado a EPSON; entorno 3D más simple que RobotStudio para modelado CAD avanzado | Menor fidelidad en retardos de E/S, variadores y funciones internas específicas de cada fabricante | Limitado a robots ABB; mayor complejidad de configuración inicial de estación y controlador |
| **Aplicaciones típicas** | Celdas *pick & place* de alta velocidad, ensamblaje electrónico, visión y manipulación con SCARA | Prototipado rápido, docencia multi-robot, trayectorias matemáticas/CAD desde Python | Ingeniería y puesta en marcha de celdas robóticas industriales ABB en planta |

**¿Qué significa cada herramienta para el equipo?**  
Tras recorrer las tres plataformas en los Laboratorios 1, 2 y 3, **RobotStudio** representa para el equipo el estándar de ingeniería de alta fidelidad para celdas industriales ABB donde los periféricos, Smart Components y enclavamientos de E/S son determinantes; **RoboDK** destaca como el puente multi-marca más flexible para conectar cálculo matemático y programación en Python directamente con manipuladores de distintos fabricantes como el Motoman MH6; y **EPSON RC+ 7.0** sintetiza la agilidad operativa para automatización SCARA de alta velocidad, integrando en una interfaz muy directa el lenguaje **SPEL+**, la instrucción especializada `Jump` y el control inmediato de E/S digitales sobre un robot compacto *all-in-one* conectado por USB.

---

## 6. Diseño técnico del gripper neumático por vacío y configuración de E/S digitales

> [!NOTE]
> *Sección lista para completar con los componentes físicos, diagrama esquemático, archivo CAD y mapa real de `IOLabels.dat` implementados en el LabSIR.*

### 6.1 Arquitectura neumática y componentes utilizados

Para manipular un huevo de forma segura y estable sin fracturar su cáscara, se diseña un **efector final neumático por vacío** acoplado al eje terminal (`J4`) del EPSON T3-401S, aprovechando las líneas neumáticas internas (`2×Ø6 mm`, `1×Ø4 mm`) y las salidas digitales integradas del manipulador (`18 DI / 12 DO` de usuario y `6 DI / 4 DO` de mano).

| Componente | Especificación / Referencia | Función en el sistema |
|---|---|---|
| **Ventosa neumática** | *[Por completar: modelo Festo / diámetro / material silicona]* | Adaptación suave a la curvatura del huevo y sellado de vacío sin dañar la cáscara |
| **Generador de vacío (Venturi) / Bomba** | *[Por completar]* | Generación de presión negativa a partir de la línea de aire comprimido |
| **Electroválvula neumática** | *[Por completar: 3/2 o 5/2, 24 VDC]* | Habilitación/corte de vacío (y soplado de liberación si aplica) comandada por DO |
| **Soporte / Acople mecánico (CAD)** | Ver archivo en [`CAD/`](./CAD/) | Unión rígida entre el eje/flange `J4` del T3-401S y el cuerpo de la ventosa |
| **Tubería, racores y regulador** | *[Por completar: manguera Ø4/Ø6 mm, presión de trabajo en bar]* | Conducción neumática y control de presión para agarre seguro |

### 6.2 Diagrama esquemático y diseño CAD

- **Esquema neumático y eléctrico:** Guardar en [`Planos/`](./Planos/) (ej. `Planos/esquema_gripper_neumatico.png`).
- **Modelos 3D del acople:** Guardar en [`CAD/`](./CAD/) (ej. `.STEP`, `.STL`, `.SAT` o `.SLDPRT`).

<!--
| Diagrama esquemático neumático / E-S | Modelo CAD / Montaje del gripper |
|:---:|:---:|
| <img src="./Planos/esquema_gripper_neumatico.png" alt="Diagrama esquemático del gripper neumático" width="380"> | <img src="./Resultados/gripper_cad_montaje.png" alt="Diseño CAD y montaje del gripper neumático" width="380"> |
| *Figura 6.1: Esquema neumático y eléctrico conectado a las E/S digitales del EPSON T3-401S.* | *Figura 6.2: Acople mecánico diseñado y ventosa instalada en el eje J4.* |
-->

### 6.3 Configuración de entradas y salidas digitales (`IOLabels.dat`)

| Etiqueta (`IOLabels`) | Tipo (`DI` / `DO`) | Bit / Canal | Elemento físico conectado | Comando SPEL+ (`On` / `Off` / `Sw`) |
|---|:---:|:---:|---|---|
| *[Ej. `Vacuo_On`]* | `DO` | *[Bit]* | Electroválvula de succión (vacío) | `On Vacuo_On` (sujetar) / `Off Vacuo_On` (soltar) |
| *[Ej. `Soplado`]* | `DO` | *[Bit]* | Pulso de descarga / liberación *(si aplica)* | `On Soplado; Wait 0.1; Off Soplado` |
| *[Ej. `Sensor_Vacuo`]* | `DI` | *[Bit]* | Vacuostato / pulsador de inicio *(si aplica)* | `Sw(Sensor_Vacuo)` |

---

## 7. Plano de planta, lógica del patrón de caballo y programación en SPEL+

### 7.1 Plano de planta (cubeta 6×5 y posiciones iniciales de los huevos)

La estación de trabajo ubica la **cubeta de 30 posiciones (6 filas × 5 columnas)** dentro de la envolvente útil del **EPSON T3-401S** (radio máximo `400 mm`, respetando el radio mínimo interno del brazo SCARA), definiendo las posiciones iniciales de los dos huevos en extremos opuestos de la cubeta.

- **Archivo del plano de planta:** Guardar en [`Planos/`](./Planos/) (ej. `Planos/plano_planta_cubeta.png`).
- **Dimensiones registradas:** *[Por completar: paso entre alveolos en X e Y en `mm`, origen del marco `Local` respecto a `World`, altura de agarre $Z_{\text{pick}}$ y altura de despeje `LimZ`.]*

<!--
<div align="center">
  <img src="./Planos/plano_planta_cubeta.png" alt="Plano de planta de la estación EPSON T3-401S y cubeta de huevos 6x5" width="560"><br>
  <em>Figura 7.1: Plano de planta acotado con la ubicación del EPSON T3-401S, envolvente de trabajo, cubeta 6×5 y posiciones iniciales de los dos huevos.</em>
</div><br>
-->

### 7.2 Estrategia de movimiento alternado con patrón de caballo de ajedrez

El problema consiste en recorrer las **30 posiciones** de la matriz `6 × 5` manipulando dos huevos (**Huevo A** y **Huevo B**) ubicados inicialmente en los extremos de la cubeta, cumpliendo simultáneamente tres restricciones:
1. **Alternancia estricta:** Se ejecuta un movimiento del Huevo A seguido de un movimiento del Huevo B (A → B → A → B ...).
2. **Regla del caballo de ajedrez:** Cada desplazamiento entre celda origen $(r_i, c_i)$ y destino $(r_f, c_f)$ satisface $(|\Delta r|, |\Delta c|) \in \{(2, 1), (1, 2)\}$.
3. **Cobertura completa sin colisión:** Entre ambos huevos se visitan las 30 posiciones de la cubeta sin intentar depositar nunca un huevo sobre la celda ocupada actualmente por el otro.

> *[Insertar aquí la tabla o secuencia final de casillas `(fila, columna)` para Huevo A y Huevo B una vez validada en el código `SPEL/Main.prg`.]*

### 7.3 Diagrama de flujo de la rutina

```mermaid
flowchart TD
    Start(["Inicio: Main()"]) --> Init["Motor On · Power Low<br>Configurar Speed / Accel / Arch / LimZ<br>Ejecutar Home"]
    Init --> Setup["Definir marco Local de la cubeta 6x5<br>Cargar posiciones iniciales (Huevo A y Huevo B)<br>y secuencia de saltos de caballo"]
    Setup --> CheckDone{"¿Se cubrieron las 30<br>posiciones de la cubeta?"}
    CheckDone -- "No" --> PickA["Huevo A: Jump a celda origen A<br>Activar vacío (On DO) · Wait estabilización"]
    PickA --> PlaceA["Jump a celda destino A (salto en L)<br>Desactivar vacío (Off DO) · Actualizar posición A"]
    PlaceA --> CheckB{"¿Corresponde siguiente<br>movimiento de Huevo B?"}
    CheckB -- "Sí" --> PickB["Huevo B: Jump a celda origen B<br>Activar vacío (On DO) · Wait estabilización"]
    PickB --> PlaceB["Jump a celda destino B (salto en L)<br>Desactivar vacío (Off DO) · Actualizar posición B"]
    PlaceB --> CheckDone
    CheckB -- "No" --> CheckDone
    CheckDone -- "Sí" --> EndHome["Asegurar salidas digitales en OFF<br>Ejecutar Home · Motor Off"]
    EndHome --> End(["Fin de la rutina"])
```

### 7.4 Arquitectura del proyecto EPSON RC+ 7.0 y anexo de código

El proyecto completo de EPSON RC+ 7.0 y el código fuente en lenguaje **SPEL+** se adjuntan en la carpeta [`SPEL/`](./SPEL/):

| Archivo / Módulo | Ubicación | Función principal |
|---|---|---|
| `Main.prg` | [`SPEL/`](./SPEL/) | Programa principal SPEL+, inicialización, secuencia alternada de caballo y subrutinas de *pick & place* |
| `robot1.pts` | [`SPEL/`](./SPEL/) | Tabla de puntos referenciados para la cubeta 6×5 y posiciones auxiliares |
| `IOLabels.dat` | [`SPEL/`](./SPEL/) | Definición de etiquetas simbólicas para las E/S digitales del gripper neumático |
| `*.sprj` | [`SPEL/`](./SPEL/) | Archivo de proyecto ejecutable en EPSON RC+ 7.0 |

> *[Al subir el proyecto a `SPEL/`, incluir aquí el extracto comentado de las funciones principales de `Main.prg`.]*

---

## 8. Resultados, evidencias y videos demostrativos

### 8.1 Evidencias gráficas (simulación en EPSON RC+ 7.0 y montaje físico)

> *[Subir las capturas y fotografías a [`Resultados/`](./Resultados/) y descomentar el bloque siguiente.]*

<!--
| Simulación en EPSON RC+ 7.0 | Implementación física en LabSIR |
|:---:|:---:|
| <img src="./Resultados/simulacion_epson_rc.png" alt="Simulación en EPSON RC+ 7.0" width="380"> | <img src="./Resultados/montaje_fisico_epson.jpg" alt="Implementación física en EPSON T3-401S" width="380"> |
| *Figura 8.1: Simulación 3D de la trayectoria con patrón de caballo en EPSON RC+ 7.0.* | *Figura 8.2: Montaje físico del EPSON T3-401S, gripper neumático por vacío y cubeta 6×5 en LabSIR.* |
-->

### 8.2 Video de simulación y ejecución física de la trayectoria (Intro LabSIR)

- **Título sugerido:** `Laboratorio 03: Simulación y Operación del Manipulador EPSON T3-401S | Equipo 5B | 2026-II`
- **Contenido:** Introducción oficial **LabSIR**, simulación completa en **EPSON RC+ 7.0** de la trayectoria alternada con patrón de caballo sobre la cubeta 6×5 y evidencia de su implementación física en el **EPSON T3-401S**.

<!--
<div align="center">

[![Video Simulación y Ejecución Lab 3 - EPSON T3-401S](https://img.youtube.com/vi/VIDEO_ID_1/maxresdefault.jpg)](https://www.youtube.com/watch?v=VIDEO_ID_1)

*Haz clic en la imagen superior para reproducir el video en YouTube*  
**Enlace directo:** [https://www.youtube.com/watch?v=VIDEO_ID_1](https://www.youtube.com/watch?v=VIDEO_ID_1)

</div>
-->

### 8.3 Video demostrativo del gripper neumático levantando un huevo (Intro LabSIR)

- **Título sugerido:** `Laboratorio 03: Gripper Neumático por Vacío en EPSON T3-401S | Equipo 5B | 2026-II`
- **Contenido:** Introducción oficial **LabSIR** y demostración del accionamiento por E/S digitales del gripper neumático por vacío levantando y depositando un huevo de manera segura y estable.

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
- *[Completar con los hallazgos técnicos durante el diseño del gripper neumático, la calibración en LabSIR y la programación en SPEL+.]*

### Dificultades encontradas y soluciones implementadas
- *[Documentar dificultades reales encontradas (ajuste de presión/ventosa en el huevo, altura `LimZ`, orientación `Lefty`/`Righty`, calibración de la cubeta 6×5) y cómo se resolvieron.]*

### Conclusiones
- *[Sintetizar las conclusiones técnicas comparando el EPSON T3-401S frente al ABB IRB 140 y Motoman MH6, y el desempeño real del sistema neumático y la trayectoria de caballo.]*

---

## 10. Referencias
- Universidad Nacional de Colombia — Curso de Robótica (2026-II). *Guía Laboratorio No. 03 — Robótica Industrial: Análisis y Operación del Manipulador EPSON T3-401S*.
- Seiko Epson Corporation. *EPSON T-Series Manipulator Manual — T3-401S (All-in-One SCARA Robot)*.
- Seiko Epson Corporation. *EPSON RC+ 7.0 User's Guide* y *SPEL+ Language Reference*.
- Yaskawa Motoman. *Referencia básica de programación y operación — Controlador DX100 / Manipulador Motoman MH6*.
- ABB Robotics (2020). *Product specification — IRB 140-6/0.8 / IRB 140T-6/0.8* (Document ID: 3HAC041346-001, Rev. Q).
