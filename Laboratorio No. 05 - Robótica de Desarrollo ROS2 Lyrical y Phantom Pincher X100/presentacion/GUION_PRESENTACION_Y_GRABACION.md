# Guion Completo de Presentacion (Canva) y Grabacion — Lab 05

**Grupo 5B:** Ariel Giovanni Cárdenas Santisteban  
**Presentacion Canva (10 diapositivas, con notas integradas):** https://www.canva.com/d/ffpCoz7NvjKhED_  
**Orden oficial de grabacion:**
1. **Presentacion con camara** (10 diapositivas explicando como resolvi cada actividad).
2. **Video 1 (Demostracion de actividades en RViz2):** Act. 4, 7–8, 13 y 14.
3. **Video 2 (Coreografia robotica completa):** 62 s con audio sincronizado.

---

## Parte 1 — Preparacion antes de grabar

1. **Descargar la intro oficial de LabSIR** (obligatoria al inicio de cada video):
   - `https://drive.google.com/file/d/1wSxw7m7n5hXOtkc8C0H0lLAxTx3BqQSe/view?usp=sharing`
2. **Para grabar la presentacion con tu camara:**
   - En Canva usa **Presentar → Presentar y grabar** (veras las notas en pantalla mientras grabas), **o**
   - En Canva haz clic en **Compartir → Descargar → Microsoft PowerPoint (.pptx)**; las notas del orador ya van incluidas en cada diapositiva listas para usar **Grabar → Desde el principio** con tu camara.
3. **Para grabar Video 1 y Video 2 en simulacion RViz2:**
   ```bash
   cd ~/colcon_ws/src/"Lab 5"
   ./grabar_demos_sim.sh launch
   ```
   Acomoda la ventana de **RViz2** en vista isometrica limpia antes de iniciar OBS / grabador de pantalla.

---

## Parte 2 — Guion de la Presentacion en Canva (10 Diapositivas · ~5 min)

*(Este texto exacto ya esta cargado en las Notas del Presentador dentro de Canva).*

### Diapositiva 1 · Portada *(~0:20)*
> *"Buenas tardes. Soy Ariel Giovanni Cárdenas Santisteban, integrante del Grupo 5B en Robótica 2026-II de la Universidad Nacional de Colombia. En esta presentación explico de forma concreta cómo desarrollé y resolví las 15 actividades del Laboratorio 5 sobre el Phantom X Pincher X100 en simulación con ROS 2 Lyrical Luth y RViz2, y al cierre muestro los dos videos de demostración: el de actividades y la coreografía final."*

### Diapositiva 2 · Arquitectura modular en tres paquetes *(~0:30)*
> *"Para cumplir con el desarrollo nativo en ROS 2 Lyrical Luth y CycloneDDS, dividí el sistema en tres paquetes. En `pincher_description` cargué el URDF dual (kit LabSIR y PX100) con las 34 mallas para visualizar en RViz2. En `pincher_control` implementé `control_servo`: en modo simulación (`use_hardware:=false`) lee los comandos en `/pincher/command` y cierra el lazo publicando `/joint_states` a 30 Hz. Finalmente, en `lab05_code` programé todos los algoritmos cinemáticos, trayectorias y coreografía, integrando tanto Web Studio como un flujo 100% por terminal sin HTML."*

### Diapositiva 3 · Cinco juntas y dimensiones medidas — Act. 1–3 *(~0:30)*
> *"Con esto resuelvo las actividades 1, 2 y 3. En la Actividad 1 verifiqué en RViz2 que el modelo del kit LabSIR corresponde a la postura segura HOME vertical hacia +Z. En la Actividad 2 identifiqué las cinco articulaciones DYNAMIXEL con sus IDs 1 a 5 y sus sentidos positivos. Y para la Actividad 3 programé `measure_stl`, que extrae directamente de las mallas 3D las longitudes reales del brazo: L1 de 54.0 mm, L2 y L3 de 99.5 mm y L4 de 83.5 mm hasta el TCP, más 70.0 mm de la base del kit, logrando un alcance radial de 282.5 mm y altura máxima de 336.5 mm desde `arm_base_link`."*

### Diapositiva 4 · Calibración y límites seguros — Act. 4–6 *(~0:30)*
> *"Para la Actividad 4 habilité el control independiente de cada una de las 5 juntas con regreso a HOME. En la Actividad 5, mi nodo `calibration` envía 5 posiciones por articulación y mide la respuesta en `/joint_states` calculando `e_q = q_deseado - q_medido`: en simulación bajo el perfil AX-12A el error máximo fue de apenas 0.12° por la cuantización de 10 bits, manteniendo el centro en 512. Y en la Actividad 6 resolví la protección bloqueando por software cualquier comando fuera de `safe_limits.yaml`, con márgenes de 24° en hombro y 30° en pinza antes de los topes URDF."*

### Diapositiva 5 · Simultáneo vs. secuencial — Act. 7–8 *(~0:25)*
> *"En la Actividad 7 verifiqué automáticamente contra `safe_limits.yaml` las cinco configuraciones de la guía y las ejecuté en simultáneo, confirmando que todas son seguras sin requerir ajustes. Para la Actividad 8 programé el mismo desplazamiento de forma secuencial en el orden fijo Base, Hombro, Codo, Muñeca y Pinza: comprobé que el modo simultáneo tarda cerca de una quinta parte del tiempo y genera una curva espacial continua del TCP, mientras el secuencial sirve para depurar cada eje aislado."*

### Diapositiva 6 · Interpolación y seguimiento sinusoidal — Act. 9–10 *(~0:30)*
> *"En la Actividad 9 resolví el movimiento suave entre configuraciones alejadas implementando interpolación lineal, cúbica C1 y quíntica C2; las gráficas demuestran cómo la cúbica y la quíntica eliminan los saltos bruscos de velocidad y aceleración propios del tramo lineal. En la Actividad 10 evalué `q(t) = q0 + A sin(2πft)` en el hombro a 30 Hz combinando dos amplitudes y dos frecuencias: el error RMSE subió proporcionalmente de 0.49° a 1.98° por el retardo del lazo discreto."*

### Diapositiva 7 · Cinemática DH e inversa analítica — Act. 11–12 *(~0:35)*
> *"En la Actividad 11 modelé la cinemática directa con Denavit–Hartenberg estándar desde `arm_base_link` hasta el TCP, aplicando un offset de −90° en el hombro para alinear q2=0 con +Z; al evaluar las cinco configuraciones de la Actividad 7 obtuve exactamente la misma posición y orientación del árbol TF en RViz2. En la Actividad 12 resolví la cinemática inversa analítica cerrada `(x, y, z, θ)` hallando q1 con `atan2`, el centro de muñeca y las ramas codo arriba y codo abajo por ley de cosenos; mi código filtra límites seguros, rechaza puntos fuera de los 199 mm de alcance y escoge la rama más cercana con error menor a 0.001 mm."*

### Diapositiva 8 · Enseñanza de poses y trazado virtual — Act. 13–14 *(~0:30)*
> *"Para la Actividad 13 implementé el modo Teach & Repeat en `teach_repeat_poses.yaml`, permitiendo guardar 8 poses con nombre, modificar el tiempo entre transiciones, reproducirlas en orden y detener en cualquier instante. Y en la Actividad 14 resolví el trazado virtual generando puntos cartesianos en el plano X = 165 mm para triángulo, cuadrado, círculo e iniciales A G; cada punto se resuelve por mi cinemática inversa y se publica como línea 3D en `/tcp_trajectory` dentro de RViz2, retirando la herramienta −25 mm en X entre trazos."*

### Diapositiva 9 · Coreografía musical en 4 pasos — Act. 15 *(~0:35)*
> *"Para el reto final de la Actividad 15 con Chipi Chipi Chapa Chapa resolví la sincronización en cuatro pasos simples: primero usé una herramienta con análisis FFT sobre el audio para detectar los ritmos a 147.7 BPM y los momentos exactos de cambio; con esos tiempos planeé la coreografía indicando en qué segundo aproximado hacer cada cambio y cuál debía ser la posición final de cada motor. Como la canción repite su estructura, repetí bloques de movimiento coordinados con la música, agregando pausas horizontales en 'amigos' y 'contigo' y un movimiento rápido al final, logrando 62 segundos autónomos en RViz2 desde HOME hasta HOME con las 5 juntas dentro de límites seguros."*

### Diapositiva 10 · Conclusiones y paso a los videos *(~0:30)*
> *"En conclusión, simular primero sobre ROS 2 Lyrical Luth y RViz2 me permitió verificar la cinemática directa e inversa por debajo de la milésima de milímetro, cuantificar el error dinámico sinusoidal y blindar todas las trayectorias con límites por software antes de mover hardware, apoyándome en una arquitectura modular tanto gráfica como por terminal. A continuación presento los dos videos en RViz2: primero la demostración de las actividades 4, 7, 8, 13 y 14, y luego la coreografía completa de 62 segundos con audio. Muchas gracias."*

---

## Parte 3 — Guion para el VIDEO 1 (Actividades 4, 7–8, 13 y 14 en RViz2)

Con **Terminal 1** ejecutando `./grabar_demos_sim.sh launch` y RViz2 visible:

```bash
cd ~/colcon_ws/src/"Lab 5"
./grabar_demos_sim.sh video1
```

**Narracion mientras corre cada bloque (explicando como resuelve la actividad):**
- **`[1/5] ACTIVIDAD 4`:** *"Con el nodo de control enviando posiciones individuales a cada articulación en `/pincher/command`, compruebo el desplazamiento independiente de base, hombro, codo, muñeca y pinza con retorno seguro a HOME."*
- **`[2/5] ACTIVIDAD 7`:** *"Aquí ejecuto simultáneamente con interpolación cúbica las cinco configuraciones de la Actividad 7, verificando en RViz2 que todas permanecen dentro de los límites seguros."*
- **`[3/5] ACTIVIDAD 8`:** *"Ahora resuelvo la Actividad 8 enviando la configuración 4 eje por eje en el orden Base, Hombro, Codo, Muñeca y Pinza, evidenciando la trayectoria quebrada y mayor duración frente al modo simultáneo."*
- **`[4/5] ACTIVIDAD 13`:** *"Para la Actividad 13 reproduzco automáticamente las ocho poses almacenadas en mi archivo YAML de Teach & Repeat en el orden registrado hasta regresar a HOME."*
- **`[5/5] ACTIVIDAD 14`:** *"Finalmente resuelvo la Actividad 14 calculando por cinemática inversa analítica cada vértice cartesiano y publicando la estela 3D sobre `/tcp_trajectory` en RViz2 para triángulo, cuadrado, círculo y las iniciales A G del Grupo 5B."*

---

## Parte 4 — Guion para el VIDEO 2 (Coreografia Robotica — 62 s)

```bash
cd ~/colcon_ws/src/"Lab 5"
./grabar_demos_sim.sh video2
```

**Introduccion breve antes de los 62 s:**
> *"Presento la ejecución autónoma de la Actividad 15 en RViz2 sobre la canción Chipi Chipi Chapa Chapa (147.7 BPM). A partir del análisis FFT de ritmos y cambios planeé los tiempos y posiciones finales de las cinco articulaciones en YAML, repitiendo secuencias rítmicas con interpolación suave desde HOME inicial hasta HOME final durante 62 segundos sin intervención manual."*

*(Recuerda anteponer la intro oficial de LabSIR al editar ambos videos).*
