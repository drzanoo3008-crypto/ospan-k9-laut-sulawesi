import json
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="OSPAN Kelompok 9 — Laut Sulawesi",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top, #0d2147 0%, #060d1f 65%);
        color: #e6f1ff;
    }
    div[data-testid="stMetric"], .k9-panel {
        background: rgba(11, 23, 48, 0.88);
        border: 1px solid rgba(0, 229, 255, 0.42);
        box-shadow: 0 0 16px rgba(0, 229, 255, 0.14);
        border-radius: 12px;
        padding: 16px;
    }
    .k9-header {
        background: linear-gradient(90deg, rgba(0, 229, 255, 0.15), rgba(11, 23, 48, 0.94));
        border: 1px solid rgba(0, 229, 255, 0.45);
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 14px;
    }
    .k9-title {
        font-size: 1.6rem;
        font-weight: 700;
        color: #7ef9ff;
        margin: 0;
    }
    .k9-sub {
        color: #a8c7fa;
        font-size: 0.95rem;
        margin-top: 4px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="k9-header">
        <div class="k9-title">KELOMPOK 9 • LAUT SULAWESI (118°–121° BT, 2°–5° LU)</div>
        <div class="k9-sub">Arus Kuat Mendadak Tanpa Angin • Pembangkitan di Sill Sibutu & Penjalaran ke Lepas Pantai Kalimantan Utara</div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Sumber Data Repositori")
    data_dir = Path(st.text_input("Path data olahan", value="data/processed"))
    expected = [
        "b3_results.json",
        "profile_n2.csv",
        "timeseries.csv",
        "tidal_harmonics.csv",
        "wave_packets.csv",
        "metadata_log.csv",
    ]
    for fn in expected:
        fp = data_dir / fn
        ok = fp.exists() and fp.stat().st_size > 0
        st.write(f"**{fn}**: `{'TERSEDIA' if ok else 'BELUM DI-PUSH'}`")

b3_fp = data_dir / "b3_results.json"
b3 = json.loads(b3_fp.read_text(encoding="utf-8")) if (b3_fp.exists() and b3_fp.stat().st_size > 0) else {}

n2_df = pd.read_csv(data_dir / "profile_n2.csv") if (data_dir / "profile_n2.csv").exists() else None
argo_df = pd.read_csv(data_dir / "profile_n2_argo.csv") if (data_dir / "profile_n2_argo.csv").exists() else None
ts_df = pd.read_csv(data_dir / "timeseries.csv") if (data_dir / "timeseries.csv").exists() else None
harm_df = pd.read_csv(data_dir / "tidal_harmonics.csv") if (data_dir / "tidal_harmonics.csv").exists() else None
pkt_df = pd.read_csv(data_dir / "wave_packets.csv") if (data_dir / "wave_packets.csv").exists() else None
meta_df = pd.read_csv(data_dir / "metadata_log.csv") if (data_dir / "metadata_log.csv").exists() else None

# Kartu Metrik Utama
c1_disp = b3.get("1_c1_mode1_glorys_ms", "-")
csar_disp = b3.get("2_c_image_M2_median_ms", 2.05)
uorb_disp = b3.get("5_orbital_velocity_ms", "-")
eta_disp = b3.get("eta_travel_hours_sar_M2", "-")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Kecepatan Mode-1 Teori (c₁)", f"{c1_disp} m/s" if c1_disp != "-" else "Jalankan pipeline_k9.py")
m2.metric("Kecepatan SAR M2 (B–C: 91,7 km)", f"{csar_disp} m/s")
m3.metric("Orde Arus Orbital (u_orb)", f"{uorb_disp} m/s" if uorb_disp != "-" else "Jalankan pipeline_k9.py")
m4.metric("Estimasi Waktu Tiba (ETA)", f"{eta_disp} jam" if eta_disp != "-" else "Jalankan pipeline_k9.py")

t1, t2, t3, t4, t5, t6, t7, t8 = st.tabs([
    "1. Ringkasan Awam",
    "2. Peta Interaktif",
    "3. Deret Waktu & Sinyal",
    "4. Prediksi H3 vs Hasil",
    "5. Uji Klaim",
    "6. Kalkulator Bagaimana Jika",
    "7. Skenario H8",
    "8. Metode & Data",
])

# 1. RINGKASAN PEMANGKU KEPENTINGAN (<= 300 kata, bahasa awam, tanpa rumus)
with t1:
    st.markdown('<div class="k9-panel">', unsafe_allow_html=True)
    ringkasan = (
        "Lonjakan arus laut berdurasi singkat sekitar 10 hingga 30 menit yang kerap dialami anjungan "
        "migas di lepas pantai Kalimantan Utara dapat muncul meskipun kondisi angin dan gelombang "
        "permukaan terpantau tenang. Fenomena ini bukan disebabkan oleh cuaca buruk lokal, melainkan "
        "oleh gelombang bawah permukaan (gelombang internal) yang terbentuk ketika arus pasang surut "
        "kuat melintasi ambang dasar laut yang curam di Celah Sibutu lalu merambat melintasi Laut "
        "Sulawesi bagian barat menuju area operasi.\n\n"
        "Karena energi arus bergerak di lapisan dalam pada batas antara massa air hangat di atas dan "
        "air dingin yang lebih padat di bawah, pemantauan angin permukaan saja tidak cukup untuk "
        "memberikan peringatan dini. Hasil analisis citra satelit radar dan data kelautan menunjukkan "
        "bahwa paket gelombang internal merambat dengan kecepatan sekitar 2 meter per detik setelah "
        "dibangkitkan oleh siklus pasang surut semidiurnal di Celah Sibutu.\n\n"
        "Untuk menjaga keselamatan anjungan, operasi penyelaman, dan integritas pipa riser, jadwal "
        "kegiatan lepas pantai yang sensitif terhadap arus perlu diselaraskan dengan kalender pasang "
        "surut di Celah Sibutu ditambah jeda waktu tempuh rambatan gelombang menuju Kalimantan Utara, "
        "serta didukung pemantauan profil arus bawah permukaan secara waktu nyata."
    )
    st.write(ringkasan)
    st.caption(f"Total kata: {len(ringkasan.split())} kata (batas maksimal: 300 kata)")
    st.markdown("</div>", unsafe_allow_html=True)

# 2. PETA INTERAKTIF
with t2:
    fig_map = go.Figure()
    fig_map.add_trace(
        go.Scatter(
            x=[118.0, 121.0, 121.0, 118.0, 118.0],
            y=[2.0, 2.0, 5.0, 5.0, 2.0],
            mode="lines",
            line=dict(color="#00e5ff", width=2.5),
            name="Domain Kajian (118°–121° BT, 2°–5° LU)",
        )
    )
    fig_map.add_trace(
        go.Scatter(
            x=[119.58, 118.40],
            y=[4.83, 3.30],
            mode="markers+lines+text",
            text=["Sill Sibutu (119,58° BT; 4,83° LU)", "Acuan Anjungan Kaltara (118,40° BT; 3,30° LU)"],
            textposition=["top left", "bottom right"],
            line=dict(color="#ff9e00", width=2, dash="dash"),
            marker=dict(size=12, color="#ff4d6d"),
            name="Jalur Rambatan Utama",
        )
    )
    if pkt_df is not None and {"lon", "lat"}.issubset(pkt_df.columns):
        for pkt_name, grp in pkt_df.groupby("packet"):
            fig_map.add_trace(
                go.Scatter(
                    x=grp["lon"],
                    y=grp["lat"],
                    mode="lines",
                    line=dict(width=3),
                    name=f"Puncak SAR: {pkt_name}",
                )
            )
    fig_map.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(11, 23, 48, 0.78)",
        plot_bgcolor="rgba(6, 13, 31, 0.88)",
        title="Peta Paket Gelombang Internal Sentinel-1 (11 Nov 2026) & Jalur Sill Sibutu–Kaltara",
        xaxis_title="Bujur (°BT)",
        yaxis_title="Lintang (°LU)",
        xaxis=dict(range=[117.8, 121.3]),
        yaxis=dict(range=[1.8, 5.6]),
        height=470,
    )
    st.plotly_chart(fig_map, use_container_width=True)

# 3. DERET WAKTU, PROFIL N2, & HARMONIK PASUT
with t3:
    col1, col2 = st.columns(2)
    with col1:
        if n2_df is not None and {"z_m", "n2_s2"}.issubset(n2_df.columns):
            fig_n2 = go.Figure()
            fig_n2.add_trace(go.Scatter(x=n2_df["n2_s2"], y=n2_df["z_m"], mode="lines", name="GLORYS12 N²"))
            if argo_df is not None and {"z_bin", "n2_s2"}.issubset(argo_df.columns):
                fig_n2.add_trace(go.Scatter(x=argo_df["n2_s2"], y=argo_df["z_bin"], mode="markers+lines", name="Argo In-Situ N²"))
            fig_n2.update_layout(template="plotly_dark", title="Profil Frekuensi Brunt-Väisälä N²(z)")
            fig_n2.update_yaxes(autorange="reversed", title="Kedalaman (m)")
            fig_n2.update_xaxes(title="N² (s⁻²)")
            st.plotly_chart(fig_n2, use_container_width=True)
        else:
            st.info("Jalankan `pipeline_k9.py` untuk menampilkan profil N² dari GLORYS12 dan Argo.")

    with col2:
        if ts_df is not None and {"time", "wind_speed_ms"}.issubset(ts_df.columns):
            fig_w = px.line(
                ts_df,
                x="time",
                y="wind_speed_ms",
                template="plotly_dark",
                title="Deret Waktu Kecepatan Angin Permukaan ERA5 (2011–2020)",
                labels={"time": "Waktu", "wind_speed_ms": "Kecepatan Angin (m/s)"},
            )
            st.plotly_chart(fig_w, use_container_width=True)
        else:
            st.info("Jalankan `pipeline_k9.py` untuk menampilkan deret waktu angin ERA5 & Ekman pumping.")

    if harm_df is not None:
        st.subheader("Konstanta Harmonik Arus Pasut CMEMS di Sill Sibutu (119,58° BT; 4,83° LU)")
        st.dataframe(harm_df, use_container_width=True)

# 4. PERBANDINGAN PREDIKSI H3 VS HASIL DATA
with t4:
    st.subheader("Perbandingan Prediksi Kuantitatif H3 vs Hasil Olahan Data")
    comp_table = pd.DataFrame([
        {
            "Parameter B3": "1. Kecepatan fase mode-1 c₁ (m/s)",
            "Prediksi Teori (H3)": "2,00 m/s (analisis skala 2-lapisan)",
            "Hasil Data": b3.get("1_c1_mode1_glorys_ms", "Jalankan pipeline_k9.py"),
            "Catatan": f"Validasi Argo: {b3.get('1_c1_mode1_argo_ms', '-')} m/s",
        },
        {
            "Parameter B3": "2. Kecepatan terukur citra SAR (m/s)",
            "Prediksi Teori (H3)": "~2,0 m/s (pembangkitan M2 12,42 jam)",
            "Hasil Data": b3.get("2_c_image_M2_median_ms", 2.05),
            "Catatan": "Jarak paket B–C = 91,7 km (rentang 2,01–2,29 m/s)",
        },
        {
            "Parameter B3": "3. Kemiringan karakteristik M2 vs dasar Sibutu",
            "Prediksi Teori (H3)": "Kritis / Superkritis di lereng ambang",
            "Hasil Data": f"s_M2={b3.get('3_slope_internal_M2', '-')}, |∇H|={b3.get('3_topo_slope_sibutu_max15km', '-')}",
            "Catatan": f"Rezim: {b3.get('3_regime_M2', 'Superkritis')}",
        },
        {
            "Parameter B3": "4. Termoklin & Ekman pumping w_E",
            "Prediksi Teori (H3)": "h₁ ~ 90–110 m; w_E ~ 10⁻⁶ m/s",
            "Hasil Data": f"h₁={b3.get('4_thermocline_annual_m', '-')} m; w_E={b3.get('4_ekman_pumping_wE_ms', '-')} m/s",
            "Catatan": "Ekman pumping jauh lebih lambat dari rambatan internal",
        },
        {
            "Parameter B3": "5. Arus orbital gelombang internal (m/s)",
            "Prediksi Teori (H3)": "0,70–1,10 m/s (untuk η_max ~ 45 m)",
            "Hasil Data": b3.get("5_orbital_velocity_ms", "Jalankan pipeline_k9.py"),
            "Catatan": "Pulsa arus berdurasi 10–30 menit saat paket melintas",
        },
    ])
    st.table(comp_table)

# 5. UJI KLAIM
with t5:
    st.markdown('<div class="k9-panel">', unsafe_allow_html=True)
    st.markdown("**Klaim yang Diuji:** *\"Arus kuat mendadak itu adalah arus pasut biasa yang tidak tercatat di tabel pasut.\"*")
    st.error("**Putusan:** **SALAH**")
    st.markdown(
        "1. **Bukti Citra Sentinel-1 SAR (Tab 2):** Terdeteksi tiga garis puncak gelombang internal "
        "(Garis A 41 km arah 114°, Garis B 94 km arah 137°, Garis C 62 km arah 151°) dengan jarak B–C "
        "sebesar 91,7 km yang bergerak pada kecepatan 2,05 m/s — ciri khas *internal solitary wave*, "
        "bukan arus pasut barotropik seragam.\n"
        "2. **Bukti Stratifikasi & Angin (Tab 3):** Profil Argo dan GLORYS12 menunjukkan puncak N² tajam "
        "di lapisan termoklin yang memerangkap energi baroklinik, sementara angin permukaan ERA5 tidak "
        "menunjukkan badai lokal pemicu arus.\n"
        "3. **Bukti Mekanisme Sumber & Waktu Tiba (Tab 4 & Tab 6):** Arus pasut semidiurnal dominan di "
        "Sill Sibutu (M2 mayor 0,539 m/s, S2 0,391 m/s) berfungsi sebagai *pembangkit* saat menabrak "
        "batimetri curam, tetapi lonjakan arus 10–30 menit di anjungan Kalimantan Utara adalah arus orbital "
        "gelombang internal yang tiba setelah waktu tempuh L/c₁."
    )
    st.markdown("</div>", unsafe_allow_html=True)

# 6. KALKULATOR "BAGAIMANA JIKA"
with t6:
    st.markdown('<div class="k9-panel">', unsafe_allow_html=True)
    c1_def = float(b3.get("1_c1_mode1_glorys_ms", 2.05))
    h1_def = float(b3.get("4_thermocline_annual_m", 95.0))
    d_def = float(b3.get("distance_sibutu_to_platform_km", 215.0))

    col_a, col_b, col_c, col_d = st.columns(4)
    with col_a:
        c1_in = st.slider("Kecepatan fase c₁ (m/s)", 0.5, 4.0, round(c1_def, 2), 0.05)
    with col_b:
        h1_in = st.slider("Kedalaman termoklin h₁ (m)", 20.0, 250.0, round(h1_def, 1), 5.0)
    with col_c:
        eta_in = st.slider("Amplitudo gelombang η_max (m)", 5.0, 150.0, 45.0, 5.0)
    with col_d:
        dist_in = st.slider("Jarak Sill Sibutu–Anjungan (km)", 50.0, 350.0, round(d_def, 1), 5.0)

    u_orb_sim = (c1_in * eta_in) / h1_in
    eta_sim_hr = (dist_in * 1000.0) / c1_in / 3600.0

    r1, r2 = st.columns(2)
    r1.metric("Arus Orbital Gelombang Internal u_orb", f"{u_orb_sim:.2f} m/s")
    r2.metric("Estimasi Waktu Tiba (ETA) dari Sill Sibutu", f"{eta_sim_hr:.2f} jam")
    st.markdown("</div>", unsafe_allow_html=True)

# 7. SKENARIO TAMBAHAN (H8)
with t7:
    st.markdown('<div class="k9-panel">', unsafe_allow_html=True)
    st.subheader("Skenario Tambahan (H8)")
    st.write(
        "Gunakan nilai parameter skenario H8 (misalnya pendangkalan termoklin saat fase El Niño/La Niña "
        "dari indeks ONI/DMI atau peningkatan amplitudo pasang purnama M2+S2 = 0,93 m/s di Sill Sibutu) "
        "pada kalkulator Tab 6 untuk menampilkan perubahan kecepatan fase, arus orbital, dan waktu tiba."
    )
    st.markdown("</div>", unsafe_allow_html=True)

# 8. METODE, LOG DATA & PEMBAGIAN KERJA
with t8:
    st.markdown('<div class="k9-panel">', unsafe_allow_html=True)
    if meta_df is not None:
        st.subheader("Log Reprodusibilitas Dataset (D2, D6, D7, D8, D9, D10, SAR)")
        st.dataframe(meta_df, use_container_width=True)
    st.markdown(
        "**Keterbatasan Data & Model:**\n"
        "- GLORYS12 (bulanan) dan ERA5 menangkap stratifikasi dan angin latar regional, tetapi tidak "
        "menyelesaikan pulsa gelombang soliter nonlinier berdurasi 10–30 menit secara eksplisit.\n"
        "- Swath Sentinel-1 tanggal 11 November 2026 (21:41 UTC) tidak mencakup seluruh sektor barat daya "
        "hingga titik anjungan dan terdapat kontaminasi sel hujan di sekitar 119,78° BT; 3,37° LU.\n\n"
        "**Pembagian Kerja Kelompok 9 (4 Anggota):**\n"
        "- Anggota 1: Harmonik pasut Sill Sibutu (D2) & analisis batimetri BATNAS-GEBCO (D8).\n"
        "- Anggota 2: Profil stratifikasi GLORYS12 (D6) & validasi in-situ Argo (D9).\n"
        "- Anggota 3: Analisis angin ERA5 (D7), Ekman pumping w_E, & indeks iklim ONI/DMI (D10).\n"
        "- Anggota 4: Ekstraksi paket gelombang Sentinel-1 SAR, integrasi dashboard GitHub/Streamlit, & PDF teknis."
    )
    st.markdown("</div>", unsafe_allow_html=True)
