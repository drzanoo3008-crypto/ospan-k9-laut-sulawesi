import json
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Kelompok 9 — Laut Sulawesi (OSPAN)",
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
        background: linear-gradient(90deg, rgba(0, 229, 255, 0.14), rgba(11, 23, 48, 0.92));
        border: 1px solid rgba(0, 229, 255, 0.45);
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 14px;
    }
    .k9-title {
        font-size: 1.65rem;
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
        <div class="k9-sub">Arus Kuat Mendadak Tanpa Angin • Celah Sibutu ke Lepas Pantai Kalimantan Utara</div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Panel Status Data")
    data_dir = Path(st.text_input("Folder data olahan", value="data/processed"))
    for fname in ["b3_results.json", "profile_n2.csv", "timeseries.csv", "wave_packets.csv"]:
        fp = data_dir / fname
        ada = fp.exists() and fp.stat().st_size > 0
        st.write(f"**{fname}**: `{'SIAP' if ada else 'MENUNGGU UNDUH'}`")

b3_fp = data_dir / "b3_results.json"
b3 = json.loads(b3_fp.read_text(encoding="utf-8")) if (b3_fp.exists() and b3_fp.stat().st_size > 0) else None

n2_fp = data_dir / "profile_n2.csv"
n2_df = pd.read_csv(n2_fp) if (n2_fp.exists() and n2_fp.stat().st_size > 0) else None

# Baris kartu metrik utama di bagian atas
m1, m2, m3, m4 = st.columns(4)
m1.metric("Kecepatan Mode-1 c1", f"{b3['1_c1_mode1_ms']} m/s" if (b3 and b3.get("1_c1_mode1_ms")) else "Menunggu data")
m2.metric("Kecepatan Citra", f"{b3['2_c_image_ms']} m/s" if (b3 and b3.get("2_c_image_ms")) else "Menunggu data")
m3.metric("Arus Orbital u_orb", f"{b3['5_orbital_velocity_ms']} m/s" if (b3 and b3.get("5_orbital_velocity_ms")) else "Menunggu data")
m4.metric("Estimasi Waktu Tiba", f"{b3['eta_travel_time_hours']} jam" if (b3 and b3.get("eta_travel_time_hours")) else "Menunggu data")

if b3 is None:
    st.info(
        "Berkas data di Google Drive masih dalam proses unduh. Layout gelap dan 8 bagian dashboard "
        "sudah aktif; nilai akan terisi otomatis begitu hasil olahan masuk ke folder data."
    )

t1, t2, t3, t4, t5, t6, t7, t8 = st.tabs([
    "1. Ringkasan Awam",
    "2. Peta",
    "3. Deret Waktu & Sinyal",
    "4. Prediksi H3 vs Hasil",
    "5. Uji Klaim",
    "6. Kalkulator Bagaimana Jika",
    "7. Skenario H8",
    "8. Metode & Data",
])

with t1:
    st.markdown('<div class="k9-panel">', unsafe_allow_html=True)
    ringkasan = (
        "Lonjakan arus berdurasi singkat sekitar 10 hingga 30 menit di lepas pantai Kalimantan Utara "
        "dapat terjadi meskipun angin dan gelombang permukaan terpantau tenang. Fenomena ini berkaitan "
        "dengan gelombang internal yang dibangkitkan saat arus pasang surut melewati dasar laut curam "
        "di sekitar Celah Sibutu lalu merambat ke arah anjungan. Karena mekanismenya berbeda dari arus "
        "akibat angin permukaan, pemantauan keselamatan anjungan dan riser perlu memperhatikan fase "
        "pasang surut di Celah Sibutu serta perkiraan waktu tiba gelombang ke lokasi operasi."
    )
    st.write(ringkasan)
    st.caption(f"Panjang ringkasan: {len(ringkasan.split())} kata (batas maksimal 300 kata)")
    st.markdown("</div>", unsafe_allow_html=True)

with t2:
    fig_map = go.Figure()
    fig_map.add_trace(
        go.Scatter(
            x=[118.0, 121.0, 121.0, 118.0, 118.0],
            y=[2.0, 2.0, 5.0, 5.0, 2.0],
            mode="lines",
            line=dict(color="#00e5ff", width=2.5),
            name="Domain (118–121° BT, 2–5° LU)",
        )
    )
    fig_map.add_trace(
        go.Scatter(
            x=[119.45, 118.40],
            y=[4.75, 3.30],
            mode="markers+lines+text",
            text=["Celah Sibutu", "Anjungan Kaltara"],
            textposition="top center",
            line=dict(color="#ff9e00", width=2, dash="dash"),
            marker=dict(size=11, color="#ff4d6d"),
            name="Jalur Sibutu → Kaltara",
        )
    )
    fig_map.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(11, 23, 48, 0.75)",
        plot_bgcolor="rgba(6, 13, 31, 0.85)",
        xaxis_title="Bujur (°BT)",
        yaxis_title="Lintang (°LU)",
        xaxis=dict(range=[117.5, 121.5]),
        yaxis=dict(range=[1.5, 5.5]),
        height=430,
    )
    st.plotly_chart(fig_map, use_container_width=True)

with t3:
    if n2_df is not None and {"z_m", "n2_s2"}.issubset(n2_df.columns):
        fig_n2 = go.Figure(go.Scatter(x=n2_df["n2_s2"], y=n2_df["z_m"], mode="lines", name="N²"))
        fig_n2.update_layout(template="plotly_dark")
        fig_n2.update_yaxes(autorange="reversed", title="Kedalaman (m)")
        fig_n2.update_xaxes(title="N² (s⁻²)")
        st.plotly_chart(fig_n2, use_container_width=True)
    else:
        st.markdown('<div class="k9-panel">', unsafe_allow_html=True)
        st.write("Menunggu berkas `profile_n2.csv` dan `timeseries.csv` setelah data D6, D7, dan D9 diolah.")
        st.markdown("</div>", unsafe_allow_html=True)

with t4:
    st.table(
        pd.DataFrame([
            {"Hitungan B3": "1. Kecepatan fase mode-1 c1 (m/s)", "Prediksi H3": "Kunci di H3", "Hasil Data": b3.get("1_c1_mode1_ms") if b3 else "Menunggu data"},
            {"Hitungan B3": "2. Kecepatan dari citra SAR/sunglint (m/s)", "Prediksi H3": "Kunci di H3", "Hasil Data": b3.get("2_c_image_ms") if b3 else "Menunggu data"},
            {"Hitungan B3": "3. Rasio kemiringan karakteristik vs dasar Sibutu", "Prediksi H3": "Kunci di H3", "Hasil Data": b3.get("3_ratio_M2_to_topo") if b3 else "Menunggu data"},
            {"Hitungan B3": "4. Termoklin musiman & Ekman pumping w_E", "Prediksi H3": "Kunci di H3", "Hasil Data": b3.get("4_ekman_pumping_wE_ms") if b3 else "Menunggu data"},
            {"Hitungan B3": "5. Orde arus orbital gelombang internal (m/s)", "Prediksi H3": "Kunci di H3", "Hasil Data": b3.get("5_orbital_velocity_ms") if b3 else "Menunggu data"},
        ])
    )

with t5:
    st.markdown('<div class="k9-panel">', unsafe_allow_html=True)
    st.markdown("**Putusan awal:** **Salah** (lonjakan arus 10–30 menit saat angin tenang terkait propagasi gelombang internal dari Celah Sibutu, bukan sekadar arus pasut biasa di tabel pasut permukaan).")
    st.write("Hubungkan 2–3 bukti terukur ke peta paket gelombang, deret waktu/profil N², dan estimasi waktu tiba setelah data terolah.")
    st.markdown("</div>", unsafe_allow_html=True)

with t6:
    st.markdown('<div class="k9-panel">', unsafe_allow_html=True)
    c1 = st.slider("Kecepatan fase c1 (m/s)", 0.5, 4.0, 2.0, 0.05)
    h1 = st.slider("Kedalaman lapisan atas / termoklin h1 (m)", 20.0, 250.0, 100.0, 5.0)
    eta = st.slider("Amplitudo gelombang η_max (m)", 5.0, 150.0, 50.0, 5.0)
    jarak_km = st.slider("Jarak Celah Sibutu ke anjungan (km)", 50.0, 350.0, 180.0, 10.0)
    k1, k2 = st.columns(2)
    k1.metric("Orde arus orbital u_orb (m/s)", f"{(c1 * eta) / h1:.2f} m/s")
    k2.metric("Estimasi waktu tempuh L/c1 (jam)", f"{(jarak_km * 1000.0) / c1 / 3600.0:.2f} jam")
    st.markdown("</div>", unsafe_allow_html=True)

with t7:
    st.markdown('<div class="k9-panel">', unsafe_allow_html=True)
    st.write("Isi jawaban kuantitatif skenario tambahan H8 menggunakan kerangka yang sama setelah skenario diumumkan.")
    st.markdown("</div>", unsafe_allow_html=True)

with t8:
    st.markdown('<div class="k9-panel">', unsafe_allow_html=True)
    meta_fp = Path("metadata_log.csv")
    if meta_fp.exists() and meta_fp.stat().st_size > 0:
        st.dataframe(pd.read_csv(meta_fp), use_container_width=True)
    st.write("Domain 118°–121° BT, 2°–5° LU. Lengkapi tanggal unduh, versi, keterbatasan, dan pembagian kerja 4 anggota.")
    st.markdown("</div>", unsafe_allow_html=True)
