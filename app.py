import streamlit as st
import pandas as pd
import plotly.express as px
from collections import deque

# --- CONFIGURACIÓN GENERAL ---
st.set_page_config(
    page_title="OS Kernel Scheduler Profiler",
    page_icon="🖥️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- ESTILOS CSS AVANZADOS ---
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {background: transparent !important;}

    .stApp {
        background-color: #0b1120;
        color: #f1f5f9;
    }

    /* Encabezado principal */
    .hero-box {
        background: linear-gradient(125deg, #0f172a 0%, #1e1b4b 55%, #0f172a 100%);
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-left: 6px solid #38bdf8;
        padding: 1.6rem 2rem;
        border-radius: 14px;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
    }
    .hero-box h1 {
        color: #f8fafc;
        margin: 0;
        font-size: 1.95rem;
        font-weight: 800;
        letter-spacing: -0.5px;
    }
    .hero-box p {
        color: #cbd5e1;
        margin: 0.45rem 0 0 0;
        font-size: 0.98rem;
    }

    /* Tarjetas de especificaciones de Kernel (Linux vs Windows) */
    .os-card-linux {
        background: linear-gradient(145deg, rgba(16, 185, 129, 0.12), rgba(15, 23, 42, 0.9));
        border: 1px solid rgba(16, 185, 129, 0.45);
        border-top: 4px solid #10b981;
        padding: 1.2rem 1.4rem;
        border-radius: 12px;
        margin-bottom: 1rem;
    }
    .os-card-win {
        background: linear-gradient(145deg, rgba(59, 130, 246, 0.12), rgba(15, 23, 42, 0.9));
        border: 1px solid rgba(59, 130, 246, 0.45);
        border-top: 4px solid #3b82f6;
        padding: 1.2rem 1.4rem;
        border-radius: 12px;
        margin-bottom: 1rem;
    }
    .os-title {
        font-size: 1.15rem;
        font-weight: 700;
        margin-bottom: 0.4rem;
        color: #f8fafc;
    }
    .os-spec {
        font-size: 0.88rem;
        color: #cbd5e1;
        line-height: 1.5;
    }

    /* Tarjetas KPI */
    div[data-testid="stMetric"] {
        background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid #334155;
        padding: 14px 18px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
    }
    div[data-testid="stMetricLabel"] {
        color: #94a3b8 !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #38bdf8 !important;
        font-size: 1.55rem !important;
        font-weight: 700 !important;
    }

    /* Banner de diagnóstico */
    .insight-banner {
        background: rgba(30, 41, 59, 0.85);
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-left: 5px solid #10b981;
        padding: 1rem 1.4rem;
        border-radius: 10px;
        margin: 0.8rem 0 1.2rem 0;
        color: #e2e8f0;
        font-size: 0.95rem;
    }
</style>
""", unsafe_allow_html=True)

# --- ENCABEZADO ---
st.markdown("""
<div class="hero-box">
    <h1>🖥️ OS Kernel Scheduler Profiler — Simulador Realista de CPU</h1>
    <p>Análisis comparativo de planificación clásica (FCFS, SJF, SRTF, Round Robin) y simulación de núcleos reales: <b>Linux Kernel 6.x (EEVDF)</b> vs. <b>Windows 11 (MLFQ)</b>.</p>
</div>
""", unsafe_allow_html=True)

# --- BARRA LATERAL ---
st.sidebar.header("🎛️ Configuración del Simulador")

escenario = st.sidebar.selectbox(
    "📂 Cargar Carga de Trabajo (Workload)",
    [
        "1. Multitarea Real (Render + UI + Audio + Red)",
        "2. Efecto Convoy Clásico (Académico)",
        "3. Alta Concurrencia I/O (Microservicios)",
        "4. Carga Pesada de Servidor (CPU-Bound)"
    ]
)

escenarios_datos = {
    "1. Multitarea Real (Render + UI + Audio + Red)": [
        {"Proceso": "Compilador_C++ (CPU)", "Llegada": 0.0, "Rafaga": 24.0},
        {"Proceso": "Evento_UI_Mouse (Interactivo)", "Llegada": 1.5, "Rafaga": 1.2},
        {"Proceso": "Buffer_Audio (Tiempo Real)", "Llegada": 3.0, "Rafaga": 1.5},
        {"Proceso": "Socket_Red_API (I/O)", "Llegada": 4.5, "Rafaga": 4.0},
        {"Proceso": "Consulta_SSD (I/O)", "Llegada": 6.0, "Rafaga": 3.5},
    ],
    "2. Efecto Convoy Clásico (Académico)": [
        {"Proceso": "P1", "Llegada": 0.0, "Rafaga": 8.0},
        {"Proceso": "P2", "Llegada": 1.0, "Rafaga": 2.0},
        {"Proceso": "P3", "Llegada": 2.0, "Rafaga": 1.0},
        {"Proceso": "P4", "Llegada": 3.0, "Rafaga": 3.0},
    ],
    "3. Alta Concurrencia I/O (Microservicios)": [
        {"Proceso": "Auth_Token", "Llegada": 0.0, "Rafaga": 2.0},
        {"Proceso": "DB_Query_1", "Llegada": 0.5, "Rafaga": 3.5},
        {"Proceso": "Cache_Redis", "Llegada": 1.0, "Rafaga": 1.0},
        {"Proceso": "JSON_Parser", "Llegada": 1.5, "Rafaga": 2.5},
        {"Proceso": "Logger_Async", "Llegada": 2.0, "Rafaga": 1.5},
    ],
    "4. Carga Pesada de Servidor (CPU-Bound)": [
        {"Proceso": "Video_Encode_1", "Llegada": 0.0, "Rafaga": 35.0},
        {"Proceso": "Backup_Zip", "Llegada": 2.0, "Rafaga": 28.0},
        {"Proceso": "Indexador_Archivos", "Llegada": 4.0, "Rafaga": 18.0},
        {"Proceso": "Monitor_Sistema", "Llegada": 5.0, "Rafaga": 2.0},
    ]
}

st.sidebar.markdown("---")
st.sidebar.subheader("🧪 Parámetros Modelos Clásicos")
costo_cs = st.sidebar.slider(
    "Cambio de Contexto Clásico (ms)",
    min_value=0.0,
    max_value=3.0,
    value=0.5,
    step=0.1,
    help="Penalización aplicada a FCFS, SJF, SRTF y Round Robin estándar."
)
quantum = st.sidebar.slider(
    "Quantum Round Robin Clásico (ms)",
    min_value=1.0,
    max_value=15.0,
    value=3.0,
    step=0.5
)

st.sidebar.markdown("---")
st.sidebar.subheader("🐧🪟 Parámetros Kernels Reales")
win_mode = st.sidebar.radio(
    "Perfil de Quantum Windows:",
    ["Windows 11 Desktop (31.25 ms)", "Windows Server (187.5 ms)"],
    help="Windows Desktop usa 6 unidades de quantum (31.25 ms); Windows Server usa 36 unidades (187.5 ms) para maximizar throughput."
)
q_windows = 31.25 if "Desktop" in win_mode else 187.5
q_linux = 3.0
cs_linux = 0.02   # ~20 microsegundos (registros + impacto caché L1/TLB)
cs_windows = 0.04 # ~40 microsegundos (dispatcher + cambio de hilo + caché)

# --- 1. TABLA DE ENTRADA EDITABLE ---
st.subheader("1️⃣ Cola de Procesos (Ráfagas en milisegundos)")
datos_iniciales = pd.DataFrame(escenarios_datos[escenario])
df_editado = st.data_editor(datos_iniciales, num_rows="dynamic", use_container_width=True, key=escenario)

df_procesos = df_editado.dropna(subset=["Proceso", "Llegada", "Rafaga"]).copy()
df_procesos = df_procesos[df_procesos["Rafaga"] > 0]

# --- FUNCIONES AUXILIARES ---
def agregar_gantt(historial, proceso, inicio, fin):
    if fin - inicio <= 1e-9:
        return
    if historial and historial[-1]["Proceso"] == proceso and abs(historial[-1]["Fin"] - inicio) < 1e-7:
        historial[-1]["Fin"] = fin
        historial[-1]["Duracion"] = round(fin - historial[-1]["Inicio"], 3)
        historial[-1]["Etiqueta"] = f"{proceso} ({round(historial[-1]['Inicio'], 2)}→{round(fin, 2)})"
    else:
        etiqueta = "CS" if proceso == "Cambio Contexto" else ("Libre" if proceso == "CPU Ociosa" else f"{proceso} ({round(inicio, 2)}→{round(fin, 2)})")
        historial.append({
            "Proceso": proceso,
            "Inicio": round(inicio, 3),
            "Fin": round(fin, 3),
            "Duracion": round(fin - inicio, 3),
            "Etiqueta": etiqueta
        })

def construir_resultados(procesos_info, inicios, fines):
    resultados = []
    for i, p in enumerate(procesos_info):
        llegada = float(p["Llegada"])
        rafaga = float(p["Rafaga"])
        inicio = inicios[i]
        fin = fines[i]
        t_respuesta = max(0.0, inicio - llegada)
        t_retorno = max(rafaga, fin - llegada)
        t_espera = max(0.0, t_retorno - rafaga)
        alerta = "⚠️ Inanición" if t_espera > (3 * rafaga) else "✅ Óptimo"

        resultados.append({
            "Proceso": p["Proceso"],
            "Llegada (ms)": round(llegada, 2),
            "Ráfaga (ms)": round(rafaga, 2),
            "1er Inicio (ms)": round(inicio, 2),
            "Fin (ms)": round(fin, 2),
            "T. Espera (ms)": round(t_espera, 2),
            "T. Retorno (ms)": round(t_retorno, 2),
            "T. Respuesta (ms)": round(t_respuesta, 2),
            "Estado": alerta
        })
    return pd.DataFrame(resultados)

# --- 2. MOTORES DE SIMULACIÓN ---
def simular_fcfs(df, cs):
    procs = df.reset_index(drop=True).to_dict("records")
    orden = sorted(range(len(procs)), key=lambda i: (procs[i]["Llegada"], i))
    t, ultimo, cambios = 0.0, None, 0
    inicios, fines, gantt = {}, {}, []

    for idx in orden:
        p = procs[idx]
        if t < p["Llegada"]:
            agregar_gantt(gantt, "CPU Ociosa", t, p["Llegada"])
            t = p["Llegada"]
        if ultimo is not None and ultimo != idx and cs > 0:
            agregar_gantt(gantt, "Cambio Contexto", t, t + cs)
            t += cs
            cambios += 1
        inicios[idx] = t
        t += p["Rafaga"]
        fines[idx] = t
        agregar_gantt(gantt, p["Proceso"], inicios[idx], fines[idx])
        ultimo = idx

    return construir_resultados(procs, inicios, fines), pd.DataFrame(gantt), cambios, t

def simular_sjf(df, cs):
    procs = df.reset_index(drop=True).to_dict("records")
    n = len(procs)
    completados = [False] * n
    t, ultimo, cambios = 0.0, None, 0
    inicios, fines, gantt = {}, {}, []

    while sum(completados) < n:
        disponibles = [i for i in range(n) if not completados[i] and procs[i]["Llegada"] <= t + 1e-9]
        if not disponibles:
            prox = min(procs[i]["Llegada"] for i in range(n) if not completados[i])
            agregar_gantt(gantt, "CPU Ociosa", t, prox)
            t = prox
            continue
        idx = min(disponibles, key=lambda i: (procs[i]["Rafaga"], procs[i]["Llegada"], i))
        if ultimo is not None and ultimo != idx and cs > 0:
            agregar_gantt(gantt, "Cambio Contexto", t, t + cs)
            t += cs
            cambios += 1
        inicios[idx] = t
        t += procs[idx]["Rafaga"]
        fines[idx] = t
        agregar_gantt(gantt, procs[idx]["Proceso"], inicios[idx], fines[idx])
        completados[idx] = True
        ultimo = idx

    return construir_resultados(procs, inicios, fines), pd.DataFrame(gantt), cambios, t

def simular_srtf(df, cs):
    procs = df.reset_index(drop=True).to_dict("records")
    n = len(procs)
    restante = [float(p["Rafaga"]) for p in procs]
    t, ultimo, cambios = 0.0, None, 0
    inicios, fines, gantt = {}, {}, []

    while any(r > 1e-9 for r in restante):
        disponibles = [i for i in range(n) if restante[i] > 1e-9 and procs[i]["Llegada"] <= t + 1e-9]
        if not disponibles:
            prox = min(procs[i]["Llegada"] for i in range(n) if restante[i] > 1e-9)
            agregar_gantt(gantt, "CPU Ociosa", t, prox)
            t = prox
            continue
        idx = min(disponibles, key=lambda i: (restante[i], procs[i]["Llegada"], i))
        if ultimo is not None and ultimo != idx and cs > 0:
            agregar_gantt(gantt, "Cambio Contexto", t, t + cs)
            t += cs
            cambios += 1
        if idx not in inicios:
            inicios[idx] = t
        futuras = [procs[i]["Llegada"] for i in range(n) if procs[i]["Llegada"] > t + 1e-9]
        ejecucion = min(restante[idx], min(futuras) - t) if futuras else restante[idx]
        agregar_gantt(gantt, procs[idx]["Proceso"], t, t + ejecucion)
        t += ejecucion
        restante[idx] -= ejecucion
        ultimo = idx
        if restante[idx] <= 1e-9:
            restante[idx] = 0.0
            fines[idx] = t

    return construir_resultados(procs, inicios, fines), pd.DataFrame(gantt), cambios, t

def simular_rr(df, cs, q):
    procs = df.reset_index(drop=True).to_dict("records")
    n = len(procs)
    orden = sorted(range(n), key=lambda i: (procs[i]["Llegada"], i))
    restante = [float(p["Rafaga"]) for p in procs]
    cola = deque()
    t, ptr, ultimo, cambios = 0.0, 0, None, 0
    inicios, fines, gantt = {}, {}, []

    while ptr < n and procs[orden[ptr]]["Llegada"] <= t + 1e-9:
        cola.append(orden[ptr])
        ptr += 1

    while cola or ptr < n:
        if not cola:
            prox = procs[orden[ptr]]["Llegada"]
            agregar_gantt(gantt, "CPU Ociosa", t, prox)
            t = prox
            while ptr < n and procs[orden[ptr]]["Llegada"] <= t + 1e-9:
                cola.append(orden[ptr])
                ptr += 1
        idx = cola.popleft()
        if ultimo is not None and ultimo != idx and cs > 0:
            agregar_gantt(gantt, "Cambio Contexto", t, t + cs)
            t += cs
            cambios += 1
            while ptr < n and procs[orden[ptr]]["Llegada"] <= t + 1e-9:
                cola.append(orden[ptr])
                ptr += 1
        if idx not in inicios:
            inicios[idx] = t
        ejecucion = min(restante[idx], q)
        agregar_gantt(gantt, procs[idx]["Proceso"], t, t + ejecucion)
        t += ejecucion
        restante[idx] -= ejecucion
        ultimo = idx
        while ptr < n and procs[orden[ptr]]["Llegada"] <= t + 1e-9:
            cola.append(orden[ptr])
            ptr += 1
        if restante[idx] > 1e-9:
            cola.append(idx)
        else:
            restante[idx] = 0.0
            fines[idx] = t

    return construir_resultados(procs, inicios, fines), pd.DataFrame(gantt), cambios, t

def simular_linux_eevdf(df, cs=0.02, base_slice=3.0):
    procs = df.reset_index(drop=True).to_dict("records")
    n = len(procs)
    restante = [float(p["Rafaga"]) for p in procs]
    vruntime = [0.0] * n
    t, ultimo, cambios = 0.0, None, 0
    inicios, fines, gantt = {}, {}, []

    while any(r > 1e-9 for r in restante):
        disponibles = [i for i in range(n) if restante[i] > 1e-9 and procs[i]["Llegada"] <= t + 1e-9]
        if not disponibles:
            prox = min(procs[i]["Llegada"] for i in range(n) if restante[i] > 1e-9)
            agregar_gantt(gantt, "CPU Ociosa", t, prox)
            t = prox
            continue

        idx = min(disponibles, key=lambda i: (vruntime[i] + restante[i], procs[i]["Llegada"], i))
        if ultimo is not None and ultimo != idx and cs > 0:
            agregar_gantt(gantt, "Cambio Contexto", t, t + cs)
            t += cs
            cambios += 1

        if idx not in inicios:
            inicios[idx] = t

        ejecucion = min(restante[idx], base_slice)
        agregar_gantt(gantt, procs[idx]["Proceso"], t, t + ejecucion)
        t += ejecucion
        restante[idx] -= ejecucion
        vruntime[idx] += ejecucion
        ultimo = idx

        if restante[idx] <= 1e-9:
            restante[idx] = 0.0
            fines[idx] = t

    return construir_resultados(procs, inicios, fines), pd.DataFrame(gantt), cambios, t

# --- 3. EJECUCIÓN Y RENDERIZADO ---
if not df_procesos.empty:
    rafaga_total = df_procesos["Rafaga"].sum()

    mapa_colores = {
        "Cambio Contexto": "#ef4444",
        "CPU Ociosa": "#475569"
    }
    paleta_procesos = ["#38bdf8", "#10b981", "#f59e0b", "#a855f7", "#ec4899", "#14b8a6", "#f97316", "#6366f1"]
    for i, nombre_p in enumerate(df_procesos["Proceso"].unique()):
        mapa_colores[str(nombre_p)] = paleta_procesos[i % len(paleta_procesos)]

    # --- SECCIÓN PRINCIPAL: COMPARATIVA REAL LINUX VS WINDOWS ---
    st.subheader("2️⃣ Comparativa Realista de Sistemas Operativos: Linux vs. Windows 11")

    col_linux_info, col_win_info = st.columns(2)
    with col_linux_info:
        st.markdown(f"""
        <div class="os-card-linux">
            <div class="os-title">🐧 Linux (Kernel 6.x — Planificador EEVDF)</div>
            <div class="os-spec">
                • <b>Base Slice (Quantum):</b> <code>{q_linux} ms</code> (alta capacidad de respuesta)<br>
                • <b>Cambio de Contexto Efectivo:</b> <code>{cs_linux} ms</code> (~20 µs incl. caché L1/TLB)<br>
                • <b>Estrategia:</b> Plazos virtuales elegibles; evita inanición sin castigar tareas interactivas.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_win_info:
        st.markdown(f"""
        <div class="os-card-win">
            <div class="os-title">🪟 Windows 11 ({win_mode.split(' (')[0]} — MLFQ)</div>
            <div class="os-spec">
                • <b>Quantum Asignado:</b> <code>{q_windows} ms</code> (múltiplo del tick de 15.625 ms)<br>
                • <b>Cambio de Contexto Efectivo:</b> <code>{cs_windows} ms</code> (~40 µs incl. dispatcher/caché)<br>
                • <b>Estrategia:</b> Prioriza estabilidad de ventanas y bajo overhead por cambios de contexto.
            </div>
        </div>
        """, unsafe_allow_html=True)

    df_res_linux, df_gantt_linux, cs_count_linux, t_tot_linux = simular_linux_eevdf(df_procesos, cs_linux, q_linux)
    df_res_win, df_gantt_win, cs_count_win, t_tot_win = simular_rr(df_procesos, cs_windows, q_windows)

    uso_linux = (rafaga_total / t_tot_linux * 100) if t_tot_linux > 0 else 0
    uso_win = (rafaga_total / t_tot_win * 100) if t_tot_win > 0 else 0

    df_os_comp = pd.DataFrame([
        {
            "Sistema Operativo": "🐧 Linux Kernel 6.x (EEVDF)",
            "Quantum (ms)": q_linux,
            "Costo CS (ms)": cs_linux,
            "T. Espera Prom. (ms)": round(df_res_linux["T. Espera (ms)"].mean(), 2),
            "T. Retorno Prom. (ms)": round(df_res_linux["T. Retorno (ms)"].mean(), 2),
            "T. Respuesta Prom. (ms)": round(df_res_linux["T. Respuesta (ms)"].mean(), 2),
            "Cambios Contexto": cs_count_linux,
            "Uso Efectivo CPU (%)": round(uso_linux, 2)
        },
        {
            "Sistema Operativo": f"🪟 {win_mode.split(' (')[0]} (MLFQ)",
            "Quantum (ms)": q_windows,
            "Costo CS (ms)": cs_windows,
            "T. Espera Prom. (ms)": round(df_res_win["T. Espera (ms)"].mean(), 2),
            "T. Retorno Prom. (ms)": round(df_res_win["T. Retorno (ms)"].mean(), 2),
            "T. Respuesta Prom. (ms)": round(df_res_win["T. Respuesta (ms)"].mean(), 2),
            "Cambios Contexto": cs_count_win,
            "Uso Efectivo CPU (%)": round(uso_win, 2)
        }
    ])

    st.dataframe(df_os_comp, use_container_width=True, hide_index=True)

    resp_l = df_os_comp.loc[0, "T. Respuesta Prom. (ms)"]
    resp_w = df_os_comp.loc[1, "T. Respuesta Prom. (ms)"]

    st.markdown(f"""
    <div class="insight-banner">
        💡 <b>Conclusión Técnica para Exposición:</b> Con esta carga de trabajo, <b>Linux (EEVDF)</b> logra un tiempo de respuesta promedio de <b>{resp_l} ms</b> frente a <b>{resp_w} ms</b> en <b>Windows</b> (una diferencia de <b>{round(resp_w - resp_l, 2)} ms</b> en fluidez interactiva), realizando <b>{cs_count_linux} cambios de contexto</b> frente a los <b>{cs_count_win}</b> de Windows.
    </div>
    """, unsafe_allow_html=True)

    # Gráficos de Gantt lado a lado (Linux vs Windows)
    g1, g2 = st.columns(2)
    with g1:
        fig_l = px.bar(
            df_gantt_linux, base="Inicio", x="Duracion", y="Proceso", color="Proceso",
            orientation="h", text="Etiqueta", color_discrete_map=mapa_colores,
            title="Diagrama de Gantt — Linux Kernel 6.x (EEVDF)"
        )
        fig_l.update_yaxes(autorange="reversed", showgrid=False)
        fig_l.update_xaxes(gridcolor="rgba(148,163,184,0.15)", title="Tiempo (ms)")
        fig_l.update_layout(height=320, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#e2e8f0"), showlegend=False)
        st.plotly_chart(fig_l, use_container_width=True)

    with g2:
        fig_w = px.bar(
            df_gantt_win, base="Inicio", x="Duracion", y="Proceso", color="Proceso",
            orientation="h", text="Etiqueta", color_discrete_map=mapa_colores,
            title=f"Diagrama de Gantt — {win_mode.split(' (')[0]}"
        )
        fig_w.update_yaxes(autorange="reversed", showgrid=False)
        fig_w.update_xaxes(gridcolor="rgba(148,163,184,0.15)", title="Tiempo (ms)")
        fig_w.update_layout(height=320, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#e2e8f0"), showlegend=False)
        st.plotly_chart(fig_w, use_container_width=True)

    st.markdown("---")

    # --- SECCIÓN SECUNDARIA: ALGORITMOS TEÓRICOS CLÁSICOS ---
    st.subheader("3️⃣ Comparativa de Algoritmos Teóricos Base")

    simulaciones = {
        "FCFS": simular_fcfs(df_procesos, costo_cs),
        "SJF": simular_sjf(df_procesos, costo_cs),
        "SRTF": simular_srtf(df_procesos, costo_cs),
        f"Round Robin (Q={quantum})": simular_rr(df_procesos, costo_cs, quantum),
    }

    resumen = []
    for nombre_alg, (df_res, _, cambios, t_total) in simulaciones.items():
        uso_cpu = (rafaga_total / t_total * 100) if t_total > 0 else 0
        alertas = (df_res["Estado"].str.contains("Inanición")).sum()
        resumen.append({
            "Algoritmo": nombre_alg,
            "T. Espera Prom. (ms)": round(df_res["T. Espera (ms)"].mean(), 2),
            "T. Retorno Prom. (ms)": round(df_res["T. Retorno (ms)"].mean(), 2),
            "T. Respuesta Prom. (ms)": round(df_res["T. Respuesta (ms)"].mean(), 2),
            "Cambios Contexto": cambios,
            "Uso Efectivo CPU (%)": round(uso_cpu, 1),
            "Alertas Inanición": alertas
        })

    df_comparativa = pd.DataFrame(resumen)
    st.dataframe(df_comparativa, use_container_width=True, hide_index=True)

    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        st.download_button(
            label="📥 Descargar Comparativa Linux vs Windows (CSV)",
            data=df_os_comp.to_csv(index=False).encode("utf-8"),
            file_name="linux_vs_windows_cpu.csv",
            mime="text/csv"
        )
    with col_dl2:
        st.download_button(
            label="📥 Descargar Comparativa Algoritmos Clásicos (CSV)",
            data=df_comparativa.to_csv(index=False).encode("utf-8"),
            file_name="algoritmos_clasicos_cpu.csv",
            mime="text/csv"
        )

    df_melt = df_comparativa.melt(
        id_vars="Algoritmo",
        value_vars=["T. Espera Prom. (ms)", "T. Retorno Prom. (ms)", "T. Respuesta Prom. (ms)"],
        var_name="Métrica",
        value_name="Tiempo (ms)"
    )
    fig_comp = px.bar(
        df_melt, x="Algoritmo", y="Tiempo (ms)", color="Métrica", barmode="group",
        text_auto=True, color_discrete_sequence=["#38bdf8", "#a855f7", "#10b981"],
        title="Comparación de Tiempos Promedio — Algoritmos Clásicos"
    )
    fig_comp.update_layout(
        height=350, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e2e8f0"), xaxis=dict(showgrid=False), yaxis=dict(gridcolor="rgba(148,163,184,0.15)")
    )
    st.plotly_chart(fig_comp, use_container_width=True)

    # Pestañas de detalle individual
    st.subheader("4️⃣ Desglose Detallado por Algoritmo")
    tabs = st.tabs(["🐧 Linux (EEVDF)", "🪟 Windows 11"] + list(simulaciones.keys()))
    todas_vistas = [
        ("Linux Kernel 6.x (EEVDF)", (df_res_linux, df_gantt_linux, cs_count_linux, t_tot_linux)),
        (win_mode.split(" (")[0], (df_res_win, df_gantt_win, cs_count_win, t_tot_win))
    ] + list(simulaciones.items())

    for tab, (nombre_alg, (df_res, df_gantt, cambios, t_total)) in zip(tabs, todas_vistas):
        with tab:
            uso = (rafaga_total / t_total * 100) if t_total > 0 else 0
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Espera Promedio", f"{df_res['T. Espera (ms)'].mean():.2f} ms")
            c2.metric("Retorno Promedio", f"{df_res['T. Retorno (ms)'].mean():.2f} ms")
            c3.metric("Respuesta Promedio", f"{df_res['T. Respuesta (ms)'].mean():.2f} ms")
            c4.metric("Uso Efectivo CPU", f"{uso:.1f}% ({cambios} CS)")

            st.dataframe(df_res, use_container_width=True, hide_index=True)

            fig_gantt = px.bar(
                df_gantt, base="Inicio", x="Duracion", y="Proceso", color="Proceso",
                orientation="h", text="Etiqueta", color_discrete_map=mapa_colores,
                title=f"Línea de Tiempo Detallada — {nombre_alg}"
            )
            fig_gantt.update_yaxes(autorange="reversed", showgrid=False)
            fig_gantt.update_xaxes(gridcolor="rgba(148,163,184,0.15)", title="Tiempo (ms)")
            fig_gantt.update_layout(
                height=340, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#e2e8f0"), showlegend=True
            )
            st.plotly_chart(fig_gantt, use_container_width=True)
else:
    st.warning("⚠️ Agrega al menos un proceso con ráfaga mayor a 0 en la tabla superior.")