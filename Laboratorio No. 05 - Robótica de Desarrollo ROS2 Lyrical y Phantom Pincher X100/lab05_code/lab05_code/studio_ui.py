"""Interfaz web HTML/CSS/JS del Estudio de Control y Coreografia (Lab 05)."""

STUDIO_HTML = r'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lab 05 Studio — Phantom X Pincher X100 (ROS 2 Lyrical)</title>
<style>
  :root {
    --bg: #0f172a; --surface: #1e293b; --card: #243247; --border: #334155;
    --text: #f1f5f9; --muted: #94a3b8; --primary: #38bdf8; --accent: #818cf8;
    --ok: #22c55e; --warn: #f59e0b; --danger: #ef4444; --radius: 8px;
  }
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
    background: var(--bg); color: var(--text); line-height: 1.45; padding: 14px;
  }
  .app { max-width: 1360px; margin: 0 auto; background: var(--surface); border: 1px solid var(--border); border-radius: 10px; overflow: hidden; }
  .topbar {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;
    padding: 12px 18px; background: #0b1220; border-bottom: 1px solid var(--border);
  }
  .brand h1 { font-size: 1.05rem; color: var(--primary); font-weight: 700; }
  .brand small { color: var(--muted); font-size: .74rem; }
  .telemetry { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; font-family: ui-monospace, monospace; font-size: .76rem; }
  .pill { background: var(--card); border: 1px solid var(--border); padding: 4px 9px; border-radius: 99px; }
  .pill strong { color: var(--primary); }
  .safety-btns { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
  .btn {
    padding: 6px 12px; border-radius: 6px; border: 1px solid var(--border);
    background: var(--card); color: var(--text); font-size: .78rem; font-weight: 600;
    cursor: pointer; transition: .12s;
  }
  .btn:hover { border-color: var(--primary); color: var(--primary); }
  .btn-primary { background: #0284c7; border-color: #0284c7; color: #fff; }
  .btn-primary:hover { background: #0369a1; color: #fff; }
  .btn-ok { background: #16a34a; border-color: #16a34a; color: #fff; }
  .btn-ok:hover { background: #15803d; color: #fff; }
  .btn-danger { background: #dc2626; border-color: #dc2626; color: #fff; }
  .btn-danger:hover { background: #b91c1c; color: #fff; }
  .btn-warn { background: #d97706; border-color: #d97706; color: #fff; }
  .btn-sm { padding: 4px 8px; font-size: .72rem; }
  .btn:disabled { opacity: .45; cursor: not-allowed; }

  .tabs { display: flex; flex-wrap: wrap; background: #162032; border-bottom: 1px solid var(--border); padding: 0 12px; gap: 2px; }
  .tab {
    padding: 10px 13px; border: none; background: none; color: var(--muted); font-size: .79rem;
    font-weight: 600; cursor: pointer; border-bottom: 2px solid transparent;
  }
  .tab:hover { color: var(--text); }
  .tab.active { color: var(--primary); border-bottom-color: var(--primary); }
  .tab-panel { display: none; padding: 16px 18px; }
  .tab-panel.active { display: block; }

  .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 14px; }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); padding: 14px; margin-bottom: 12px; }
  .card h2 { font-size: .88rem; color: var(--primary); margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; }
  .row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 8px; }
  label.sm { font-size: .76rem; color: var(--muted); }
  input[type=number], input[type=text], select {
    background: #0f172a; color: var(--text); border: 1px solid var(--border);
    border-radius: 5px; padding: 5px 8px; font-size: .8rem;
  }
  input[type=range] { accent-color: var(--primary); cursor: pointer; }
  table { width: 100%; border-collapse: collapse; font-size: .77rem; }
  th, td { border-bottom: 1px solid var(--border); padding: 6px 8px; text-align: left; }
  th { color: var(--primary); font-weight: 600; }
  canvas { background: #0b1220; border: 1px solid var(--border); border-radius: 6px; display: block; width: 100%; }

  .joint-slider-row { display: grid; grid-template-columns: 110px 1fr 74px 66px; gap: 10px; align-items: center; margin-bottom: 8px; }
  .badge { display: inline-block; padding: 2px 8px; border-radius: 99px; font-size: .7rem; font-weight: 700; }
  .badge-ok { background: rgba(34,197,94,.18); color: #4ade80; border: 1px solid rgba(34,197,94,.4); }
  .badge-bad { background: rgba(239,68,68,.18); color: #f87171; border: 1px solid rgba(239,68,68,.4); }
  .statusbar {
    padding: 8px 18px; background: #0b1220; border-top: 1px solid var(--border);
    font-size: .75rem; color: var(--muted); display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px;
  }
  .kf-scroll { max-height: 310px; overflow-y: auto; border: 1px solid var(--border); border-radius: 6px; }
  .kf-row-active { background: rgba(56,189,248,.14); }
</style>
</head>
<body>
<div class="app">
  <div class="topbar">
    <div class="brand">
      <h1>Lab 05 Studio — Phantom X Pincher X100</h1>
      <small>ROS 2 Lyrical Luth &middot; Cinematica DH &middot; Estudio de Coreografia Musical</small>
    </div>
    <div class="telemetry">
      <div class="pill">q(&deg;): <strong id="topJoints">0, 0, 0, 0, 0</strong></div>
      <div class="pill">TCP arm (mm): <strong id="topTcp">0, 0, 336.5</strong></div>
      <div class="pill">Tarea: <strong id="topTask">Listo</strong></div>
    </div>
    <div class="safety-btns">
      <button class="btn btn-sm" onclick="apiPost('/api/home')">HOME</button>
      <button class="btn btn-sm btn-ok" onclick="apiPost('/api/torque',{enabled:true})">Torque ON</button>
      <button class="btn btn-sm btn-warn" onclick="apiPost('/api/torque',{enabled:false})">Torque OFF</button>
      <button class="btn btn-sm" onclick="apiPost('/api/stop')">Detener tarea</button>
      <button class="btn btn-sm btn-danger" onclick="apiPost('/api/emergency_stop')">PARADA SW</button>
    </div>
  </div>

  <div class="tabs">
    <button class="tab active" data-tab="t15">Act 15 &middot; Estudio Coreografia</button>
    <button class="tab" data-tab="t4">Act 4 &middot; Individual</button>
    <button class="tab" data-tab="t6">Act 6 &middot; Limites</button>
    <button class="tab" data-tab="t78">Act 7 y 8 &middot; Simultaneo / Secuencial</button>
    <button class="tab" data-tab="t910">Act 9 y 10 &middot; Trayectorias</button>
    <button class="tab" data-tab="t1112">Act 11 y 12 &middot; FK / IK</button>
    <button class="tab" data-tab="t13">Act 13 &middot; Poses YAML</button>
    <button class="tab" data-tab="t14">Act 14 &middot; Trazado</button>
  </div>

  <!-- ACT 15: CHOREOGRAPHY STUDIO -->
  <div id="t15" class="tab-panel active">
    <div class="card">
      <h2>
        <span>Estudio Disenador de Coreografia Musical (Actividad 15)</span>
        <span id="choreoValidBadges"></span>
      </h2>
      <div class="row">
        <label class="sm">Coreografia YAML:</label>
        <select id="chSelect"></select>
        <button class="btn btn-sm" onclick="loadSelectedChoreo()">Cargar</button>
        <input type="text" id="chNewName" placeholder="nueva_coreo.yaml" style="width:170px;">
        <button class="btn btn-sm btn-primary" onclick="saveCurrentChoreo()">Guardar YAML</button>
        <span style="flex:1"></span>
        <label class="sm">Audio (.mp3/.wav/.ogg):</label>
        <select id="chAudioSelect"></select>
        <input type="file" id="chAudioUpload" accept=".mp3,.wav,.ogg,.m4a" style="font-size:.74rem;max-width:220px;">
      </div>
      <div class="row">
        <label class="sm">Titulo:</label>
        <input type="text" id="chTitle" style="width:260px;">
        <label class="sm">BPM:</label>
        <input type="number" id="chBpm" value="152" step="0.5" style="width:76px;">
        <label class="sm">Offset 1er beat (s):</label>
        <input type="number" id="chBeatOffset" value="0.0" step="0.05" style="width:76px;">
        <button class="btn btn-sm" onclick="detectBeatsFromAudio()">Auto-detectar BPM/Beats</button>
        <button class="btn btn-sm" onclick="generateBeatGrid()">Generar rejilla BPM</button>
        <button class="btn btn-sm" onclick="repeatChoreoCycle()">&#8635; Repetir ciclo (+1 vuelta)</button>
        <label class="sm"><input type="checkbox" id="chZoomChoreo" checked onchange="drawWaveCanvas()"> Zoom a coreografia</label>
        <label class="sm"><input type="checkbox" id="chPreviewRviz" checked> Previsualizar en RViz en tiempo real</label>
      </div>
      <canvas id="chWaveCanvas" height="135" style="cursor:crosshair;"></canvas>
      <div class="row" style="margin-top:8px;">
        <button class="btn btn-sm btn-ok" onclick="studioPlay(false)">&#9654; Reproducir en Estudio</button>
        <button class="btn btn-sm" onclick="studioPause()">&#10074;&#10074; Pausa</button>
        <button class="btn btn-sm btn-primary" onclick="studioPlay(true)">&#9654; Ejecutar Coreografia Completa (ROS 2 + Audio)</button>
        <button class="btn btn-sm btn-danger" onclick="studioStopAll()">&#9632; Detener</button>
        <label class="sm">Velocidad:</label>
        <select id="chSpeed">
          <option value="0.5">0.5x</option>
          <option value="0.75">0.75x</option>
          <option value="1.0" selected>1.0x</option>
        </select>
        <span class="pill">Tiempo cursor: <strong id="chCursorTime">0.00 s</strong></span>
        <span class="pill">Seccion: <strong id="chCurSection">—</strong></span>
      </div>
      <audio id="chAudioEl" controls style="width:100%;height:34px;margin-top:4px;"></audio>
    </div>

    <div class="grid-2">
      <div class="card">
        <h2>Editor de Pose en Cursor <small style="color:var(--muted);font-weight:400;">Atajo: tecla <b>K</b> para estampar keyframe</small></h2>
        <div id="chSliders"></div>
        <div class="row">
          <label class="sm">Seccion:</label>
          <input type="text" id="chKfSection" value="Paso ritmico" style="width:170px;">
          <label class="sm">Interp:</label>
          <select id="chKfInterp">
            <option value="cubic" selected>cubic</option>
            <option value="linear">linear</option>
            <option value="hold">hold</option>
          </select>
          <button class="btn btn-sm btn-ok" onclick="stampKeyframeAtCursor()">+ Estampar en t actual (K)</button>
        </div>
        <div class="row">
          <span class="sm" style="color:var(--muted);font-size:.74rem;">Pasos rapidos:</span>
          <button class="btn btn-sm" onclick="setChoreoPose([0,0,0,0,0],'HOME')">HOME</button>
          <button class="btn btn-sm" onclick="setChoreoPose([-45,15,-25,25,35],'Giro Izq + Pinza')">Giro Izq</button>
          <button class="btn btn-sm" onclick="setChoreoPose([45,15,-25,25,-35],'Giro Der + Pinza')">Giro Der</button>
          <button class="btn btn-sm" onclick="setChoreoPose([0,-30,55,-35,40],'Ola Arriba')">Ola Arriba</button>
          <button class="btn btn-sm" onclick="setChoreoPose([0,30,-45,25,-40],'Ola Abajo')">Ola Abajo</button>
          <button class="btn btn-sm" onclick="setChoreoPose([0,-20,40,-20,55],'Snap Pinza')">Snap Pinza</button>
          <select id="chAct13Preset" onchange="applyAct13Pose(this.value)" style="max-width:150px;"><option value="">+ Pose Act 13...</option></select>
        </div>
        <div class="row" style="border-top:1px solid var(--border);padding-top:8px;margin-top:6px;">
          <label class="sm">Rellenar ritmo t1..t2:</label>
          <input type="number" id="chFillT1" value="8.0" step="0.5" style="width:65px;">
          <input type="number" id="chFillT2" value="24.0" step="0.5" style="width:65px;">
          <label class="sm">Cada N beats:</label>
          <input type="number" id="chFillBeats" value="2" min="1" max="16" style="width:52px;">
          <select id="chFillStyle">
            <option value="pedro">Alternar Giro Izq/Der + Pinza</option>
            <option value="wave">Alternar Ola Arriba/Abajo</option>
            <option value="snap">Alternar Centro + Snap Pinza</option>
          </select>
          <button class="btn btn-sm btn-primary" onclick="fillRhythmSegment()">Generar tramo</button>
        </div>
      </div>

      <div class="card">
        <h2>Keyframes de la Coreografia (<span id="chKfCount">0</span>)</h2>
        <div class="kf-scroll">
          <table>
            <thead><tr><th>t (s)</th><th>Seccion</th><th>Interp</th><th>[W, S, E, Wr, G]</th><th>Acciones</th></tr></thead>
            <tbody id="chKfBody"></tbody>
          </table>
        </div>
        <div id="chValidationErrors" style="margin-top:8px;font-size:.75rem;color:#fca5a5;"></div>
      </div>
    </div>
  </div>

  <!-- ACT 4 -->
  <div id="t4" class="tab-panel">
    <div class="card">
      <h2>Actividad 4 &middot; Movimiento Individual de Articulaciones</h2>
      <div id="act4Sliders"></div>
      <div class="row" style="margin-top:10px;">
        <label class="sm">Velocidad DYNAMIXEL (0-1023):</label>
        <input type="number" id="act4Speed" value="100" min="0" max="1023" style="width:85px;">
        <button class="btn btn-sm btn-primary" onclick="apiPost('/api/speed',{speed:parseInt(byId('act4Speed').value)})">Aplicar velocidad</button>
        <button class="btn btn-sm" onclick="apiPost('/api/home')">Regresar a HOME (0&deg;)</button>
      </div>
    </div>
  </div>

  <!-- ACT 6 -->
  <div id="t6" class="tab-panel">
    <div class="card">
      <h2>Actividad 6 &middot; Limites Seguros Experimentales</h2>
      <table>
        <thead><tr><th>Articulacion</th><th>Tope URDF</th><th>Limite Inferior (&deg;)</th><th>Limite Superior (&deg;)</th><th>Margen (&deg;)</th></tr></thead>
        <tbody id="limitsBody"></tbody>
      </table>
      <div class="row" style="margin-top:10px;">
        <button class="btn btn-sm btn-ok" onclick="saveLimits()">Guardar limites seguros (YAML)</button>
        <button class="btn btn-sm" onclick="loadLimits()">Recargar</button>
      </div>
    </div>
  </div>

  <!-- ACT 7 & 8 -->
  <div id="t78" class="tab-panel">
    <div class="grid-2">
      <div class="card">
        <h2>Actividad 7 &middot; Movimiento Simultaneo</h2>
        <div id="act7Buttons"></div>
      </div>
      <div class="card">
        <h2>Actividad 8 &middot; Movimiento Secuencial (Base &rarr; Pinza)</h2>
        <div class="row">
          <label class="sm">Configuracion:</label>
          <select id="act8Select"></select>
          <label class="sm">Delay entre juntas (s):</label>
          <input type="number" id="act8Delay" value="0.8" step="0.1" min="0.2" max="4.0" style="width:72px;">
        </div>
        <div class="row">
          <button class="btn btn-sm btn-primary" onclick="runAct8(true)">Ejecutar Secuencial</button>
          <button class="btn btn-sm btn-ok" onclick="runAct8(false)">Ejecutar Simultaneo Suave</button>
          <button class="btn btn-sm" onclick="apiPost('/api/home')">HOME</button>
        </div>
      </div>
    </div>
  </div>

  <!-- ACT 9 & 10 -->
  <div id="t910" class="tab-panel">
    <div class="grid-2">
      <div class="card">
        <h2>Actividad 9 &middot; Interpolacion (Lineal / Cubica / Quintica)</h2>
        <div class="row">
          <label class="sm">Metodo:</label>
          <select id="interpMethod">
            <option value="linear">Lineal</option>
            <option value="cubic" selected>Cubica</option>
            <option value="quintic">Quintica</option>
          </select>
          <label class="sm">Duracion (s):</label>
          <input type="number" id="interpDur" value="3.0" step="0.5" min="1" max="10" style="width:70px;">
          <button class="btn btn-sm btn-primary" onclick="runInterp(false)">Calcular</button>
          <button class="btn btn-sm btn-ok" onclick="runInterp(true)">Calcular y Ejecutar</button>
        </div>
        <canvas id="interpCanvas" height="220"></canvas>
        <div id="interpStats" class="sm" style="margin-top:6px;"></div>
      </div>
      <div class="card">
        <h2>Actividad 10 &middot; Trayectoria Sinusoidal q(t) = q0 + A sin(2&pi;ft)</h2>
        <div class="row">
          <label class="sm">Articulacion:</label>
          <select id="sinJoint">
            <option value="shoulder" selected>Hombro (shoulder)</option>
            <option value="waist">Base (waist)</option>
            <option value="elbow">Codo (elbow)</option>
            <option value="wrist">Muneca (wrist)</option>
          </select>
          <label class="sm">A (&deg;):</label><input type="number" id="sinAmp" value="30" style="width:65px;">
          <label class="sm">f (Hz):</label><input type="number" id="sinFreq" value="0.25" step="0.05" style="width:70px;">
          <button class="btn btn-sm btn-ok" onclick="runSinusoidal()">Ejecutar en Robot</button>
        </div>
      </div>
    </div>
  </div>

  <!-- ACT 11 & 12 -->
  <div id="t1112" class="tab-panel">
    <div class="grid-2">
      <div class="card">
        <h2>Actividad 11 &middot; Cinematica Directa (DH)</h2>
        <div class="row">
          <label class="sm">q1:</label><input type="number" id="fk1" value="0" style="width:64px;">
          <label class="sm">q2:</label><input type="number" id="fk2" value="0" style="width:64px;">
          <label class="sm">q3:</label><input type="number" id="fk3" value="0" style="width:64px;">
          <label class="sm">q4:</label><input type="number" id="fk4" value="0" style="width:64px;">
          <label class="sm"><input type="checkbox" id="fkKit"> Offset KIT</label>
          <button class="btn btn-sm btn-primary" onclick="calcFK(false)">Calcular FK</button>
          <button class="btn btn-sm btn-ok" onclick="calcFK(true)">Enviar al Robot</button>
        </div>
        <div id="fkOut" style="font-family:monospace;font-size:.82rem;margin-top:8px;">—</div>
      </div>
      <div class="card">
        <h2>Actividad 12 &middot; Cinematica Inversa Analitica (x, y, z, &theta;)</h2>
        <div class="row">
          <label class="sm">x(mm):</label><input type="number" id="ikX" value="180" style="width:68px;">
          <label class="sm">y(mm):</label><input type="number" id="ikY" value="0" style="width:68px;">
          <label class="sm">z(mm):</label><input type="number" id="ikZ" value="120" style="width:68px;">
          <label class="sm">&theta;(&deg;):</label><input type="number" id="ikTh" value="0" style="width:62px;">
          <button class="btn btn-sm btn-primary" onclick="calcIK(false)">Resolver IK</button>
          <button class="btn btn-sm btn-ok" onclick="calcIK(true)">Enviar mas cercana</button>
        </div>
        <div id="ikOut" style="font-family:monospace;font-size:.78rem;margin-top:8px;">—</div>
      </div>
    </div>
  </div>

  <!-- ACT 13 -->
  <div id="t13" class="tab-panel">
    <div class="grid-2">
      <div class="card">
        <h2>Actividad 13 &middot; Guardar Pose Actual (YAML)</h2>
        <div class="row">
          <input type="text" id="poseName" placeholder="Nombre de la pose (ej. Pose_Saludo)" style="flex:1;">
          <button class="btn btn-sm btn-ok" onclick="saveCurrentPose()">Guardar pose actual</button>
        </div>
        <div class="row">
          <label class="sm">Tiempo de transicion (s):</label>
          <input type="number" id="poseTrans" value="1.8" step="0.2" min="0.5" max="6" style="width:72px;">
          <button class="btn btn-sm btn-primary" onclick="apiPost('/api/poses/play',{transition_time:parseFloat(byId('poseTrans').value)})">&#9654; Reproducir todas</button>
          <button class="btn btn-sm btn-danger" onclick="apiPost('/api/stop')">Detener</button>
          <button class="btn btn-sm" onclick="deleteAllPoses()">Borrar todas</button>
        </div>
      </div>
      <div class="card">
        <h2>Poses Guardadas (<span id="poseCount">0</span>)</h2>
        <div class="kf-scroll">
          <table><thead><tr><th>Nombre</th><th>Angulos (&deg;)</th><th>Acciones</th></tr></thead><tbody id="posesBody"></tbody></table>
        </div>
      </div>
    </div>
  </div>

  <!-- ACT 14 -->
  <div id="t14" class="tab-panel">
    <div class="grid-2">
      <div class="card">
        <h2>Actividad 14 &middot; Trazado de Figuras (RViz2 Marker + IK)</h2>
        <div class="row">
          <label class="sm">Figura:</label>
          <select id="trShape">
            <option value="triangle">Triangulo</option>
            <option value="square">Cuadrado</option>
            <option value="circle">Circulo</option>
            <option value="initials">Iniciales (A G)</option>
          </select>
          <label class="sm">Tamano (cm):</label>
          <input type="number" id="trSize" value="6" min="3" max="10" step="0.5" style="width:65px;">
          <button class="btn btn-sm btn-primary" onclick="runTracing(false)">Previsualizar IK</button>
          <button class="btn btn-sm btn-ok" onclick="runTracing(true)">Trazar en RViz/Robot</button>
        </div>
        <div id="trStats" class="sm">—</div>
      </div>
      <div class="card">
        <h2>Plano Y-Z (Deseado vs. FK(IK))</h2>
        <canvas id="trCanvas" height="270"></canvas>
      </div>
    </div>
  </div>

  <div class="statusbar">
    <span id="statusMsg">Listo</span>
    <span>Puerto Web Studio: 5050 &middot; Topicos: /pincher/command, /joint_states, /tcp_trajectory</span>
  </div>
</div>

<script>
const JOINTS = ['waist', 'shoulder', 'elbow', 'wrist', 'gripper'];
const LABELS = { waist:'Base', shoulder:'Hombro', elbow:'Codo', wrist:'Muneca', gripper:'Pinza' };
let SAFE_LIMITS = { waist:[-145,145], shoulder:[-96,96], elbow:[-135,135], wrist:[-94,99], gripper:[-60,60] };
let STATE = null;

// Choreography Studio state
let CHOREO = { title:'Coreografia', bpm:152, audio_file:'', rate_hz:30, keyframes:[] };
let CHOREO_FILE = 'coreografia_chipi_chipi.yaml';
let AUDIO_PEAKS = [];
let FULL_AUDIO_PEAKS = [];
let BEAT_MARKS = [];
let AUDIO_DURATION = 62.0;
let FULL_AUDIO_DURATION = 62.0;
let STUDIO_PLAYING = false;
let STUDIO_FULL_ROS = false;
let STUDIO_START_WALL = 0;
let STUDIO_START_AUDIO = 0;
let STUDIO_CURSOR = 0.0;
let LAST_RVIZ_PREVIEW = 0;
let CH_SLIDER_VALS = { waist:0, shoulder:0, elbow:0, wrist:0, gripper:0 };
let SAVED_POSES = [];

const byId = (id) => document.getElementById(id);
const degToRad = (d) => d * Math.PI / 180.0;

document.querySelectorAll('.tab').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    byId(btn.dataset.tab).classList.add('active');
    if (btn.dataset.tab === 't15') drawWaveCanvas();
  });
});

async function apiGet(url) {
  const r = await fetch(url);
  return await r.json();
}
async function apiPost(url, payload={}) {
  const r = await fetch(url, {
    method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify(payload)
  });
  const data = await r.json();
  if (!r.ok) byId('statusMsg').textContent = 'Error: ' + (data.msg || r.status);
  return { ok: r.ok, data };
}

/* ---- Build joint sliders for Act 4 and Act 15 ---- */
function buildSliders() {
  const c4 = byId('act4Sliders');
  const c15 = byId('chSliders');
  c4.innerHTML = ''; c15.innerHTML = '';
  JOINTS.forEach(j => {
    const [lo, hi] = SAFE_LIMITS[j];
    // Act 4
    const r4 = document.createElement('div');
    r4.className = 'joint-slider-row';
    r4.innerHTML = `<span><b>${LABELS[j]}</b> <small style="color:var(--muted)">(${j})</small></span>
      <input type="range" id="s4_${j}" min="${lo}" max="${hi}" step="0.5" value="0">
      <input type="number" id="n4_${j}" min="${lo}" max="${hi}" step="0.5" value="0">
      <span id="c4_${j}" style="font-family:monospace;font-size:.78rem;color:var(--primary)">0.0&deg;</span>`;
    c4.appendChild(r4);
    const s4 = byId('s4_' + j), n4 = byId('n4_' + j);
    s4.oninput = () => { n4.value = s4.value; };
    s4.onchange = () => apiPost('/api/command', { name:[j], position_deg:[parseFloat(s4.value)] });
    n4.onchange = () => { s4.value = n4.value; apiPost('/api/command', { name:[j], position_deg:[parseFloat(n4.value)] }); };

    // Act 15 editor sliders
    const r15 = document.createElement('div');
    r15.className = 'joint-slider-row';
    r15.innerHTML = `<span><b>${LABELS[j]}</b></span>
      <input type="range" id="s15_${j}" min="${lo}" max="${hi}" step="0.5" value="0">
      <input type="number" id="n15_${j}" min="${lo}" max="${hi}" step="0.5" value="0">
      <span style="font-size:.72rem;color:var(--muted)">[${lo}, ${hi}]</span>`;
    c15.appendChild(r15);
    const s15 = byId('s15_' + j), n15 = byId('n15_' + j);
    const onChg = (val) => {
      CH_SLIDER_VALS[j] = parseFloat(val) || 0;
      s15.value = CH_SLIDER_VALS[j]; n15.value = CH_SLIDER_VALS[j];
      if (byId('chPreviewRviz').checked) sendStudioPoseToRobot(CH_SLIDER_VALS);
    };
    s15.oninput = () => onChg(s15.value);
    n15.onchange = () => onChg(n15.value);
  });
}

function sendStudioPoseToRobot(poseObj) {
  const now = performance.now();
  if (now - LAST_RVIZ_PREVIEW < 25) return;
  LAST_RVIZ_PREVIEW = now;
  apiPost('/api/command', { name: JOINTS, position_deg: JOINTS.map(j => poseObj[j] || 0) });
}

function setChoreoPose(arr, sectionLabel) {
  JOINTS.forEach((j, i) => {
    CH_SLIDER_VALS[j] = arr[i];
    byId('s15_' + j).value = arr[i];
    byId('n15_' + j).value = arr[i];
  });
  if (sectionLabel) byId('chKfSection').value = sectionLabel;
  if (byId('chPreviewRviz').checked) sendStudioPoseToRobot(CH_SLIDER_VALS);
}

/* ---- Act 6 Limits ---- */
async function loadLimits() {
  const d = await apiGet('/api/limits');
  SAFE_LIMITS = d.safe_limits;
  const body = byId('limitsBody');
  body.innerHTML = '';
  JOINTS.forEach(j => {
    const [u0, u1] = d.urdf_limits[j];
    const [s0, s1] = SAFE_LIMITS[j];
    const m = Math.min(s0 - u0, u1 - s1).toFixed(1);
    const tr = document.createElement('tr');
    tr.innerHTML = `<td><b>${LABELS[j]}</b> (${j})</td><td>[${u0}, ${u1}]&deg;</td>
      <td><input type="number" id="lim_lo_${j}" value="${s0}" style="width:80px"></td>
      <td><input type="number" id="lim_hi_${j}" value="${s1}" style="width:80px"></td>
      <td>${m}&deg;</td>`;
    body.appendChild(tr);
  });
  buildSliders();
}
async function saveLimits() {
  const safe_limits = {};
  JOINTS.forEach(j => {
    safe_limits[j] = [parseFloat(byId('lim_lo_'+j).value), parseFloat(byId('lim_hi_'+j).value)];
  });
  const res = await apiPost('/api/limits', { safe_limits });
  if (res.ok) {
    SAFE_LIMITS = res.data.safe_limits;
    await loadLimits();
    byId('statusMsg').textContent = 'Limites seguros guardados en YAML.';
  }
}

/* ---- Act 7 & 8 ---- */
function buildAct78(configs) {
  const box = byId('act7Buttons');
  const sel = byId('act8Select');
  box.innerHTML = ''; sel.innerHTML = '';
  configs.forEach(c => {
    const row = document.createElement('div');
    row.className = 'row';
    row.innerHTML = `<span style="min-width:130px;font-size:.8rem;font-weight:600">${c.name}</span>
      <code style="font-size:.76rem;color:var(--primary)">[${c.deg.join(', ')}]</code>
      <button class="btn btn-sm btn-primary">Simultaneo</button>
      <button class="btn btn-sm btn-ok">Suave (Cubica)</button>`;
    const btns = row.querySelectorAll('button');
    btns[0].onclick = () => apiPost('/api/command', { name: JOINTS, position_deg: c.deg });
    btns[1].onclick = () => apiPost('/api/command', { name: JOINTS, position_deg: c.deg, smooth: true, duration: 1.4 });
    box.appendChild(row);

    const opt = document.createElement('option');
    opt.value = JSON.stringify(c.deg);
    opt.textContent = `${c.name}: [${c.deg.join(', ')}]`;
    sel.appendChild(opt);
  });
}
function runAct8(seq) {
  const deg = JSON.parse(byId('act8Select').value);
  if (seq) apiPost('/api/sequential', { joints_deg: deg, delay: parseFloat(byId('act8Delay').value) });
  else apiPost('/api/command', { name: JOINTS, position_deg: deg, smooth: true, duration: 1.4 });
}

/* ---- Act 9 & 10 ---- */
async function runInterp(execute) {
  const res = await apiPost('/api/interpolate', {
    q_start:[0,0,0,0,0], q_end:[85,-20,55,25,0],
    duration: parseFloat(byId('interpDur').value), method: byId('interpMethod').value, execute
  });
  if (!res.ok) return;
  const d = res.data;
  byId('interpStats').textContent = `Vel max: ${d.max_vel} deg/s | Acc max: ${d.max_acc} deg/s^2`;
  const cv = byId('interpCanvas'), ctx = cv.getContext('2d');
  cv.width = cv.clientWidth || 500; const w = cv.width, h = cv.height;
  ctx.clearRect(0,0,w,h);
  const colors = ['#38bdf8','#22c55e','#f59e0b','#c084fc','#f472b6'];
  JOINTS.forEach((_, j) => {
    ctx.strokeStyle = colors[j]; ctx.lineWidth = 1.8; ctx.beginPath();
    d.q.forEach((row, i) => {
      const x = (i / (d.q.length - 1)) * (w - 20) + 10;
      const y = h/2 - (row[j] / 120.0) * (h/2 - 14);
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();
  });
}
function runSinusoidal() {
  apiPost('/api/sinusoidal', {
    joint: byId('sinJoint').value, q0: 0,
    amp: parseFloat(byId('sinAmp').value), freq: parseFloat(byId('sinFreq').value), periods: 2
  });
}

/* ---- Act 11 & 12 ---- */
async function calcFK(send) {
  const q = [1,2,3,4].map(i => parseFloat(byId('fk'+i).value) || 0);
  const res = await apiPost('/api/fk', { q_deg: q, kit_offset: byId('fkKit').checked });
  if (res.ok) {
    const r = res.data.result;
    byId('fkOut').textContent = `TCP = (${r.x_mm}, ${r.y_mm}, ${r.z_mm}) mm | RPY = (${r.roll}°, ${r.pitch}°, ${r.yaw}°)`;
  }
  if (send) apiPost('/api/command', { name: JOINTS, position_deg: [...q, 0], smooth: true, duration: 1.2 });
}
async function calcIK(send) {
  const res = await apiPost('/api/ik', {
    x_mm: parseFloat(byId('ikX').value), y_mm: parseFloat(byId('ikY').value),
    z_mm: parseFloat(byId('ikZ').value), theta_deg: parseFloat(byId('ikTh').value)
  });
  if (!res.ok) return;
  const ik = res.data.ik;
  if (!ik.solutions || !ik.solutions.length) { byId('ikOut').textContent = 'NO ALCANZABLE: ' + ik.reason; return; }
  byId('ikOut').innerHTML = ik.solutions.map(s =>
    `<div><b>${s.config}</b>: q=[${s.q_deg.join(', ')}]&deg; | z_codo=${s.z_elbow_mm}mm | err=${s.fk_error_mm}mm | ` +
    (s.valid ? '<span style="color:#4ade80">VALIDA</span>' : '<span style="color:#f87171">'+s.violations.join('; ')+'</span>') + '</div>'
  ).join('') + (ik.selected ? `<div style="margin-top:4px;color:var(--primary)">Seleccionada: ${ik.selected.config}</div>` : '');
  if (send && ik.selected) apiPost('/api/command', { name: JOINTS, position_deg: [...ik.selected.q_deg, 0], smooth: true, duration: 1.2 });
}

/* ---- Act 13 Poses ---- */
async function loadPoses() {
  const d = await apiGet('/api/poses');
  SAVED_POSES = d.poses || [];
  byId('poseCount').textContent = SAVED_POSES.length;
  const body = byId('posesBody'); body.innerHTML = '';
  const sel15 = byId('chAct13Preset');
  sel15.innerHTML = '<option value="">+ Pose Act 13...</option>';
  SAVED_POSES.forEach((p, idx) => {
    const vals = JOINTS.map(j => (p.positions && p.positions[j] !== undefined) ? p.positions[j] : 0);
    const tr = document.createElement('tr');
    tr.innerHTML = `<td><b>${p.name}</b></td><td>[${vals.join(', ')}]</td>
      <td><button class="btn btn-sm btn-primary" onclick='apiPost("/api/command",{name:JOINTS,position_deg:${JSON.stringify(vals)},smooth:true,duration:1.0})'>Ir</button>
          <button class="btn btn-sm btn-danger" onclick="deletePose(${idx})">X</button></td>`;
    body.appendChild(tr);

    const opt = document.createElement('option');
    opt.value = JSON.stringify({ name: p.name, vals });
    opt.textContent = p.name;
    sel15.appendChild(opt);
  });
}
async function saveCurrentPose() {
  const name = byId('poseName').value.trim();
  if (!name) return;
  const res = await apiPost('/api/poses', { name });
  if (res.ok) { byId('poseName').value = ''; loadPoses(); }
}
async function deletePose(idx) { await fetch('/api/poses/' + idx, { method:'DELETE' }); loadPoses(); }
async function deleteAllPoses() { await fetch('/api/poses', { method:'DELETE' }); loadPoses(); }
function applyAct13Pose(raw) {
  if (!raw) return;
  const obj = JSON.parse(raw);
  setChoreoPose(obj.vals, obj.name);
  byId('chAct13Preset').value = '';
}

/* ---- Act 14 Tracing ---- */
async function runTracing(exec) {
  const url = exec ? '/api/tracing/run' : '/api/tracing/preview';
  const res = await apiPost(url, { shape: byId('trShape').value, size: parseFloat(byId('trSize').value)/100.0, theta_deg: 0 });
  if (!res.ok) return;
  const d = res.data;
  byId('trStats').textContent = `Puntos alcanzables: ${d.reachable_count} / ${d.total_count}`;
  const cv = byId('trCanvas'), ctx = cv.getContext('2d');
  cv.width = cv.clientWidth || 420; const w = cv.width, h = cv.height;
  ctx.clearRect(0,0,w,h);
  const all = d.desired_yz_mm.concat(d.fk_yz_mm);
  const ys = all.map(p => p[0]), zs = all.map(p => p[1]);
  const minY = Math.min(...ys) - 10, maxY = Math.max(...ys) + 10;
  const minZ = Math.min(...zs) - 10, maxZ = Math.max(...zs) + 10;
  const tx = y => 20 + ((y - minY) / Math.max(1, maxY - minY)) * (w - 40);
  const ty = z => h - 20 - ((z - minZ) / Math.max(1, maxZ - minZ)) * (h - 40);
  const drawPath = (pts, col, dash) => {
    if (!pts.length) return;
    ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.setLineDash(dash); ctx.beginPath();
    pts.forEach((p, i) => i === 0 ? ctx.moveTo(tx(p[0]), ty(p[1])) : ctx.lineTo(tx(p[0]), ty(p[1])));
    ctx.stroke(); ctx.setLineDash([]);
  };
  drawPath(d.desired_yz_mm, '#38bdf8', []);
  drawPath(d.fk_yz_mm, '#ef4444', [5,4]);
}

/* ---- Act 15 Choreography Studio ---- */
async function loadChoreoLists() {
  const d = await apiGet('/api/choreographies');
  const sel = byId('chSelect'); sel.innerHTML = '';
  (d.choreographies || []).forEach(fn => {
    const o = document.createElement('option'); o.value = fn; o.textContent = fn; sel.appendChild(o);
  });
  if (d.choreographies && d.choreographies.includes(CHOREO_FILE)) sel.value = CHOREO_FILE;
  else if (d.choreographies && d.choreographies.length) CHOREO_FILE = d.choreographies[0];

  const asel = byId('chAudioSelect'); asel.innerHTML = '<option value="">(Sin audio cargado)</option>';
  (d.audios || []).forEach(fn => {
    const o = document.createElement('option'); o.value = fn; o.textContent = fn; asel.appendChild(o);
  });
  await loadSelectedChoreo();
}

async function loadSelectedChoreo() {
  const fn = byId('chSelect').value || CHOREO_FILE;
  if (!fn) return;
  CHOREO_FILE = fn;
  const d = await apiGet('/api/choreography/' + encodeURIComponent(fn));
  if (d.data) {
    CHOREO = d.data;
    byId('chTitle').value = CHOREO.title || fn;
    byId('chBpm').value = CHOREO.bpm || 128;
    if (CHOREO.audio_file) {
      byId('chAudioSelect').value = CHOREO.audio_file;
      attachAudio(CHOREO.audio_file);
    }
    renderChoreoTable();
    updateChoreoDuration();
    drawWaveCanvas();
    renderValidation(d.validation);
  }
}

async function saveCurrentChoreo() {
  const newName = byId('chNewName').value.trim();
  const target = newName || byId('chSelect').value || CHOREO_FILE;
  CHOREO.title = byId('chTitle').value;
  CHOREO.bpm = parseFloat(byId('chBpm').value) || 128;
  CHOREO.audio_file = byId('chAudioSelect').value || '';
  const res = await apiPost('/api/choreography/' + encodeURIComponent(target), { data: CHOREO });
  if (res.ok) {
    CHOREO_FILE = res.data.filename;
    byId('chNewName').value = '';
    byId('statusMsg').textContent = 'Coreografia guardada: ' + CHOREO_FILE;
    renderValidation(res.data.validation);
    const d = await apiGet('/api/choreographies');
    const sel = byId('chSelect'); sel.innerHTML = '';
    d.choreographies.forEach(fn => { const o = document.createElement('option'); o.value = fn; o.textContent = fn; sel.appendChild(o); });
    sel.value = CHOREO_FILE;
  }
}

byId('chAudioSelect').addEventListener('change', e => attachAudio(e.target.value));
byId('chAudioUpload').addEventListener('change', async e => {
  const file = e.target.files[0];
  if (!file) return;
  byId('statusMsg').textContent = 'Subiendo audio...';
  const r = await fetch('/api/choreography/upload_audio?filename=' + encodeURIComponent(file.name), {
    method: 'POST', headers: { 'X-Filename': file.name }, body: await file.arrayBuffer()
  });
  const d = await r.json();
  if (d.status === 'ok') {
    const opt = document.createElement('option'); opt.value = d.filename; opt.textContent = d.filename;
    byId('chAudioSelect').appendChild(opt);
    byId('chAudioSelect').value = d.filename;
    CHOREO.audio_file = d.filename;
    attachAudio(d.filename);
    byId('statusMsg').textContent = 'Audio cargado: ' + d.filename;
  }
});

async function attachAudio(filename) {
  const el = byId('chAudioEl');
  if (!filename) { el.removeAttribute('src'); AUDIO_PEAKS = []; FULL_AUDIO_PEAKS = []; drawWaveCanvas(); return; }
  const url = '/api/choreography/audio/' + encodeURIComponent(filename);
  el.src = url;
  try {
    const buf = await (await fetch(url)).arrayBuffer();
    const actx = new (window.AudioContext || window.webkitAudioContext)();
    const audioBuf = await actx.decodeAudioData(buf);
    FULL_AUDIO_DURATION = audioBuf.duration;
    AUDIO_DURATION = Math.max(audioBuf.duration, getChoreoEndTime());
    const ch = audioBuf.getChannelData(0);
    const bins = 1600;
    const step = Math.max(1, Math.floor(ch.length / bins));
    FULL_AUDIO_PEAKS = [];
    for (let i = 0; i < bins; i++) {
      let mx = 0;
      for (let j = i * step; j < Math.min(ch.length, (i + 1) * step); j++) {
        const a = Math.abs(ch[j]);
        if (a > mx) mx = a;
      }
      FULL_AUDIO_PEAKS.push(mx);
    }
    AUDIO_PEAKS = FULL_AUDIO_PEAKS;
    drawWaveCanvas();
  } catch (err) {
    console.warn('No se pudo decodificar waveform:', err);
  }
}

async function detectBeatsFromAudio() {
  const filename = byId('chAudioSelect').value;
  if (!filename) { generateBeatGrid(); return; }
  const url = '/api/choreography/audio/' + encodeURIComponent(filename);
  const buf = await (await fetch(url)).arrayBuffer();
  const actx = new (window.AudioContext || window.webkitAudioContext)();
  const audioBuf = await actx.decodeAudioData(buf);
  const ch = audioBuf.getChannelData(0);
  const sr = audioBuf.sampleRate;
  const win = Math.floor(sr * 0.02);
  const energies = [];
  for (let i = 0; i + win < ch.length; i += win) {
    let s = 0;
    for (let j = 0; j < win; j++) s += ch[i + j] * ch[i + j];
    energies.push(s / win);
  }
  const avg = energies.reduce((a, b) => a + b, 0) / Math.max(1, energies.length);
  const peaks = [];
  let lastT = -1;
  energies.forEach((e, idx) => {
    const t = idx * 0.02;
    if (e > avg * 1.9 && (t - lastT) > 0.28) { peaks.push(t); lastT = t; }
  });
  if (peaks.length >= 4) {
    const diffs = [];
    for (let i = 1; i < peaks.length; i++) diffs.push(peaks[i] - peaks[i - 1]);
    diffs.sort((a, b) => a - b);
    const med = diffs[Math.floor(diffs.length / 2)];
    let bpm = 60.0 / med;
    while (bpm < 80) bpm *= 2;
    while (bpm > 180) bpm /= 2;
    byId('chBpm').value = bpm.toFixed(1);
    byId('chBeatOffset').value = peaks[0].toFixed(2);
  }
  BEAT_MARKS = peaks;
  drawWaveCanvas();
  byId('statusMsg').textContent = `Detectados ${peaks.length} picos de energia (~${byId('chBpm').value} BPM).`;
}

function generateBeatGrid() {
  const bpm = parseFloat(byId('chBpm').value) || 128;
  const off = parseFloat(byId('chBeatOffset').value) || 0;
  const step = 60.0 / bpm;
  const dur = Math.max(AUDIO_DURATION, getChoreoEndTime(), 50);
  BEAT_MARKS = [];
  for (let t = off; t <= dur; t += step) BEAT_MARKS.push(t);
  drawWaveCanvas();
}

function getChoreoEndTime() {
  const kfs = CHOREO.keyframes || [];
  return kfs.length ? Math.max(...kfs.map(k => parseFloat(k.t) || 0)) : 50.0;
}
function updateChoreoDuration() {
  FULL_AUDIO_DURATION = Math.max(byId('chAudioEl').duration || FULL_AUDIO_DURATION || 0, getChoreoEndTime(), 50.0);
  AUDIO_DURATION = FULL_AUDIO_DURATION;
}
function getCanvasDuration() {
  const zoom = byId('chZoomChoreo') && byId('chZoomChoreo').checked;
  if (zoom) return Math.max(getChoreoEndTime() + 2.0, 10.0);
  return Math.max(FULL_AUDIO_DURATION, getChoreoEndTime(), 1.0);
}

function drawWaveCanvas() {
  const cv = byId('chWaveCanvas'), ctx = cv.getContext('2d');
  cv.width = cv.clientWidth || 900; const w = cv.width, h = cv.height;
  ctx.clearRect(0, 0, w, h);
  const dur = getCanvasDuration();

  // Beat markers
  ctx.strokeStyle = 'rgba(129,140,248,0.28)'; ctx.lineWidth = 1;
  BEAT_MARKS.forEach(t => {
    if (t > dur) return;
    const x = (t / dur) * w;
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke();
  });

  // Waveform
  const peaksSrc = FULL_AUDIO_PEAKS.length ? FULL_AUDIO_PEAKS : AUDIO_PEAKS;
  if (peaksSrc.length) {
    const totalDur = Math.max(FULL_AUDIO_DURATION, dur, 1);
    const maxBin = Math.min(peaksSrc.length, Math.max(1, Math.round((dur / totalDur) * peaksSrc.length)));
    ctx.fillStyle = 'rgba(56,189,248,0.45)';
    const bw = w / maxBin;
    for (let i = 0; i < maxBin; i++) {
      const p = peaksSrc[i];
      const barH = Math.max(2, p * (h * 0.72));
      ctx.fillRect(i * bw, (h - barH) / 2, Math.max(1, bw - 0.5), barH);
    }
  } else {
    ctx.strokeStyle = '#334155'; ctx.beginPath(); ctx.moveTo(0, h/2); ctx.lineTo(w, h/2); ctx.stroke();
    ctx.fillStyle = '#64748b'; ctx.font = '12px sans-serif';
    ctx.fillText('Sube o selecciona un MP3/WAV para ver la forma de onda, o haz clic aqui para mover el cursor temporal.', 16, h/2 - 10);
  }

  // Keyframe pins
  (CHOREO.keyframes || []).forEach(k => {
    const kt = parseFloat(k.t);
    if (kt > dur) return;
    const x = (kt / dur) * w;
    ctx.strokeStyle = '#22c55e'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(x, 4); ctx.lineTo(x, h - 4); ctx.stroke();
    ctx.fillStyle = '#22c55e'; ctx.fillRect(x - 4, 2, 8, 8);
  });

  // Cursor playhead
  const cx = Math.min(w, (STUDIO_CURSOR / dur) * w);
  ctx.strokeStyle = '#ef4444'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(cx, 0); ctx.lineTo(cx, h); ctx.stroke();
}

byId('chWaveCanvas').addEventListener('click', e => {
  const rect = e.target.getBoundingClientRect();
  const frac = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
  STUDIO_CURSOR = frac * getCanvasDuration();
  byId('chCursorTime').textContent = STUDIO_CURSOR.toFixed(2) + ' s';
  const ael = byId('chAudioEl');
  if (ael.src && isFinite(ael.duration)) ael.currentTime = Math.min(STUDIO_CURSOR, ael.duration);
  previewInterpolatedAt(STUDIO_CURSOR);
  drawWaveCanvas();
});

function samplePoseAtTime(t) {
  const kfs = (CHOREO.keyframes || []).slice().sort((a, b) => a.t - b.t);
  if (!kfs.length) return { pose: { waist:0, shoulder:0, elbow:0, wrist:0, gripper:0 }, section: '—' };
  if (t <= kfs[0].t) return { pose: kfs[0].joints, section: kfs[0].section };
  if (t >= kfs[kfs.length - 1].t) return { pose: kfs[kfs.length - 1].joints, section: kfs[kfs.length - 1].section };
  for (let i = 0; i < kfs.length - 1; i++) {
    const a = kfs[i], b = kfs[i + 1];
    if (t >= a.t && t <= b.t) {
      const tau = (t - a.t) / Math.max(1e-4, b.t - a.t);
      let s = 3 * tau * tau - 2 * tau * tau * tau;
      if (b.interp === 'linear') s = tau;
      else if (b.interp === 'hold') s = 0;
      const pose = {};
      JOINTS.forEach(j => { pose[j] = (a.joints[j] || 0) + s * ((b.joints[j] || 0) - (a.joints[j] || 0)); });
      return { pose, section: b.section };
    }
  }
  return { pose: kfs[0].joints, section: '—' };
}

function previewInterpolatedAt(t) {
  const res = samplePoseAtTime(t);
  byId('chCurSection').textContent = res.section || '—';
  if (byId('chPreviewRviz').checked) sendStudioPoseToRobot(res.pose);
}

function studioPlay(fullRos) {
  const ael = byId('chAudioEl');
  const spd = parseFloat(byId('chSpeed').value) || 1.0;
  STUDIO_FULL_ROS = Boolean(fullRos);
  if (fullRos) {
    apiPost('/api/choreography/play', { filename: CHOREO_FILE, data: CHOREO, start_time: 0.0, speed: spd });
    STUDIO_CURSOR = 0.0;
    if (ael.src) { ael.currentTime = 0; ael.playbackRate = spd; ael.play().catch(()=>{}); }
  } else {
    if (ael.src) { ael.playbackRate = spd; ael.play().catch(()=>{}); }
  }
  STUDIO_PLAYING = true;
  STUDIO_START_WALL = performance.now();
  STUDIO_START_AUDIO = STUDIO_CURSOR;
  requestAnimationFrame(studioTick);
}
function studioPause() {
  STUDIO_PLAYING = false;
  STUDIO_FULL_ROS = false;
  byId('chAudioEl').pause();
  apiPost('/api/stop');
}
function studioStopAll() {
  STUDIO_PLAYING = false;
  STUDIO_FULL_ROS = false;
  const ael = byId('chAudioEl'); ael.pause(); ael.currentTime = 0;
  STUDIO_CURSOR = 0.0;
  byId('chCursorTime').textContent = '0.00 s';
  apiPost('/api/stop');
  drawWaveCanvas();
}
function studioTick() {
  if (!STUDIO_PLAYING) return;
  const ael = byId('chAudioEl');
  const spd = parseFloat(byId('chSpeed').value) || 1.0;
  if (ael.src && !ael.paused) STUDIO_CURSOR = ael.currentTime;
  else STUDIO_CURSOR = STUDIO_START_AUDIO + ((performance.now() - STUDIO_START_WALL) / 1000.0) * spd;
  byId('chCursorTime').textContent = STUDIO_CURSOR.toFixed(2) + ' s';
  const res = samplePoseAtTime(STUDIO_CURSOR);
  byId('chCurSection').textContent = res.section || '—';
  if (byId('chPreviewRviz').checked && !STATE?.task?.running) sendStudioPoseToRobot(res.pose);
  drawWaveCanvas();
  if (STUDIO_FULL_ROS && STUDIO_CURSOR >= getChoreoEndTime() + 0.25) {
    STUDIO_PLAYING = false;
    STUDIO_FULL_ROS = false;
    if (ael.src && !ael.paused) ael.pause();
    return;
  }
  if (STUDIO_CURSOR >= Math.max(AUDIO_DURATION, getChoreoEndTime())) { STUDIO_PLAYING = false; return; }
  requestAnimationFrame(studioTick);
}

function repeatChoreoCycle() {
  const kfs = (CHOREO.keyframes || []).slice().sort((a, b) => a.t - b.t);
  if (kfs.length < 3) return;
  const body = kfs.filter(k => k.t >= 0.45 && k.t <= kfs[kfs.length - 1].t - 1.5);
  if (!body.length) return;
  const tStart = body[0].t;
  const tBase = kfs[kfs.length - 1].t + 0.6;
  const cleanKfs = kfs.slice(0, -1); // remove old HOME end
  body.forEach(k => {
    cleanKfs.push({
      t: Number((tBase + (k.t - tStart)).toFixed(2)),
      section: (k.section || 'Paso') + ' (Rep)',
      interp: k.interp || 'cubic',
      joints: { ...k.joints }
    });
  });
  const lastT = cleanKfs[cleanKfs.length - 1].t;
  cleanKfs.push({
    t: Number((lastT + 1.5).toFixed(2)),
    section: 'Final seguro (HOME)',
    interp: 'cubic',
    joints: { waist:0, shoulder:0, elbow:0, wrist:0, gripper:0 }
  });
  CHOREO.keyframes = cleanKfs;
  renderChoreoTable(); updateChoreoDuration(); drawWaveCanvas(); validateLocalChoreo();
  byId('statusMsg').textContent = 'Ciclo repetido (+1 vuelta completa).';
}

function stampKeyframeAtCursor() {
  const joints = {};
  JOINTS.forEach(j => joints[j] = Number((CH_SLIDER_VALS[j] || 0).toFixed(1)));
  CHOREO.keyframes = CHOREO.keyframes || [];
  CHOREO.keyframes.push({
    t: Number(STUDIO_CURSOR.toFixed(2)),
    section: byId('chKfSection').value || 'Paso',
    interp: byId('chKfInterp').value || 'cubic',
    joints
  });
  CHOREO.keyframes.sort((a, b) => a.t - b.t);
  renderChoreoTable();
  updateChoreoDuration();
  drawWaveCanvas();
  validateLocalChoreo();
}

function fillRhythmSegment() {
  const t1 = parseFloat(byId('chFillT1').value) || 8.0;
  const t2 = parseFloat(byId('chFillT2').value) || 24.0;
  const bpm = parseFloat(byId('chBpm').value) || 128;
  const nBeats = Math.max(1, parseInt(byId('chFillBeats').value) || 2);
  const style = byId('chFillStyle').value;
  const dt = (60.0 / bpm) * nBeats;
  const presets = {
    pedro: [
      { waist:-48, shoulder:15, elbow:-25, wrist:25, gripper:38 },
      { waist:48, shoulder:15, elbow:-25, wrist:25, gripper:-38 }
    ],
    wave: [
      { waist:-25, shoulder:-32, elbow:58, wrist:-30, gripper:42 },
      { waist:25, shoulder:28, elbow:-48, wrist:25, gripper:-42 }
    ],
    snap: [
      { waist:0, shoulder:-18, elbow:38, wrist:-20, gripper:52 },
      { waist:0, shoulder:-8, elbow:20, wrist:-10, gripper:-45 }
    ]
  }[style];
  let idx = 0;
  for (let t = t1; t <= t2 + 1e-6; t += dt) {
    CHOREO.keyframes.push({
      t: Number(t.toFixed(2)),
      section: `Ritmo ${style} #${idx + 1}`,
      interp: 'cubic',
      joints: { ...presets[idx % 2] }
    });
    idx++;
  }
  CHOREO.keyframes.sort((a, b) => a.t - b.t);
  renderChoreoTable(); updateChoreoDuration(); drawWaveCanvas(); validateLocalChoreo();
}

function renderChoreoTable() {
  const kfs = (CHOREO.keyframes || []).sort((a, b) => a.t - b.t);
  byId('chKfCount').textContent = kfs.length;
  const body = byId('chKfBody'); body.innerHTML = '';
  kfs.forEach((k, idx) => {
    const vals = JOINTS.map(j => Number(k.joints?.[j] || 0).toFixed(0));
    const tr = document.createElement('tr');
    tr.innerHTML = `<td><input type="number" step="0.1" value="${k.t}" style="width:60px" onchange="CHOREO.keyframes[${idx}].t=parseFloat(this.value);renderChoreoTable();drawWaveCanvas();validateLocalChoreo();"></td>
      <td><input type="text" value="${k.section || ''}" style="width:130px" onchange="CHOREO.keyframes[${idx}].section=this.value"></td>
      <td><select onchange="CHOREO.keyframes[${idx}].interp=this.value">
        <option value="cubic" ${k.interp==='cubic'?'selected':''}>cubic</option>
        <option value="linear" ${k.interp==='linear'?'selected':''}>linear</option>
        <option value="hold" ${k.interp==='hold'?'selected':''}>hold</option>
      </select></td>
      <td style="font-family:monospace;font-size:.72rem">[${vals.join(', ')}]</td>
      <td>
        <button class="btn btn-sm btn-primary" onclick="testKf(${idx})">Ir</button>
        <button class="btn btn-sm btn-danger" onclick="CHOREO.keyframes.splice(${idx},1);renderChoreoTable();drawWaveCanvas();validateLocalChoreo();">X</button>
      </td>`;
    body.appendChild(tr);
  });
  validateLocalChoreo();
}
function testKf(idx) {
  const k = CHOREO.keyframes[idx];
  STUDIO_CURSOR = k.t;
  byId('chCursorTime').textContent = STUDIO_CURSOR.toFixed(2) + ' s';
  setChoreoPose(JOINTS.map(j => k.joints[j] || 0), k.section);
  drawWaveCanvas();
}
function validateLocalChoreo() {
  const kfs = CHOREO.keyframes || [];
  const dur = kfs.length >= 2 ? (kfs[kfs.length - 1].t - kfs[0].t) : 0;
  const home0 = kfs.length && JOINTS.every(j => Math.abs(kfs[0].joints?.[j] || 0) <= 0.5);
  const home1 = kfs.length && JOINTS.every(j => Math.abs(kfs[kfs.length - 1].joints?.[j] || 0) <= 0.5);
  const used5 = kfs.length >= 2 && JOINTS.every(j => {
    const arr = kfs.map(k => k.joints?.[j] || 0);
    return (Math.max(...arr) - Math.min(...arr)) >= 5.0;
  });
  const okLim = kfs.every(k => JOINTS.every(j => {
    const v = k.joints?.[j] || 0;
    return v >= SAFE_LIMITS[j][0] && v <= SAFE_LIMITS[j][1];
  }));
  renderValidation({ duration_s: dur.toFixed(1), starts_at_home: home0, ends_at_home: home1, all_joints_used: used5, within_limits: okLim, errors: [] });
}
function renderValidation(v) {
  if (!v) return;
  const b = (ok, txt) => `<span class="badge ${ok ? 'badge-ok' : 'badge-bad'}">${ok ? '✓' : '✗'} ${txt}</span> `;
  byId('choreoValidBadges').innerHTML =
    b(v.starts_at_home && v.ends_at_home, 'Inicio/Fin HOME') +
    b(v.all_joints_used, '5 articulaciones') +
    b(parseFloat(v.duration_s) >= 45.0, `${v.duration_s}s >= 45s`) +
    b(v.within_limits, 'Limites seguros');
  byId('chValidationErrors').textContent = (v.errors && v.errors.length) ? v.errors.join(' | ') : '';
}

document.addEventListener('keydown', e => {
  if (e.key.toLowerCase() === 'k' && document.activeElement.tagName !== 'INPUT') {
    if (byId('t15').classList.contains('active')) stampKeyframeAtCursor();
  }
});

/* ---- Poll ROS 2 state ---- */
async function pollState() {
  try {
    const d = await apiGet('/api/state');
    const first = (STATE === null);
    STATE = d;
    if (first) {
      SAFE_LIMITS = d.safe_limits;
      buildSliders();
      buildAct78(d.act7_configs);
      await loadLimits();
      await loadPoses();
      await loadChoreoLists();
    }
    const qArr = JOINTS.map(j => Number(d.joints_deg[j] || 0).toFixed(1));
    byId('topJoints').textContent = qArr.join(', ');
    byId('topTcp').textContent = `${d.fk_arm.x_mm}, ${d.fk_arm.y_mm}, ${d.fk_arm.z_mm}`;
    byId('topTask').textContent = d.task.running ? `${d.task.mode} (${d.task.progress}%)` : 'Listo';
    byId('statusMsg').textContent = d.task.running ? d.task.detail : d.status_text;
    JOINTS.forEach(j => {
      const el = byId('c4_' + j);
      if (el) el.textContent = Number(d.joints_deg[j] || 0).toFixed(1) + '°';
    });
  } catch (e) {}
  setTimeout(pollState, 250);
}
pollState();
</script>
</body>
</html>
'''
