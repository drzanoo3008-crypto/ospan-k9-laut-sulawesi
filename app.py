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

st.title("Kelompok 9: Laut Sulawesi — Arus Kuat Mendadak Tanpa Angin")
st.caption("Domain: 118°–121° BT, 2°–5° LU (Celah Sibutu ke lepas pantai Kalimantan Utara)")

with st.sidebar:
    st.header("Status Data")
    data_dir = Path(st.text_input("Folder data olahan", value="data/processed"))
    for fname in ["b3_results.json", "profile_n2.csv", "timeseries.csv", "wave_packets.csv"]:
        fp = data_dir / fname
        ada = fp.exists() and fp.stat().st_size > 0
        st.write(f"**{fname}**: `{'SIAP' if ada else 'BELUM ADA'}`")

b3_fp = data_dir / "b3_results.json"
b3 = json.loads(b3_fp.read_text(encoding="utf-8")) if (b3_fp.exists() and b3_fp.stat().st_size > 0) else None

n2_fp = data_dir / "profile_n2.csv"
n2_df = pd.read_csv(n2_fp) if (n2_fp.exists() and n2_fp.stat().st_size > 0) else None

if b3 is None:
    st.info(
        "Data mentah dari Google Drive masih belum tersedia/belum diolah. "
        "Dashboard 8 bagian sudah aktif; kalkulator 'Bagaimana Jika' di Tab 6 tetap bisa dipakai "
        "untuk simulasi parameter sambil menunggu data masuk."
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
    ringkasan = (
        "Lonjakan arus berdurasi singkat sekitar 10 hingga 30 menit di lepas pantai Kalimantan Utara "
        "dapat terjadi meskipun angin dan gelombang permukaan terpantau tenang. Fenomena ini berkaitan "
        "dengan gelombang internal yang dibangkitkan saat arus pasang surut melewati dasar laut curam "
        "di sekitar Celah Sibutu lalu merambat ke arah anjungan. Karena mekanismenya berbeda dari arus "
        "akibat angin permukaan, pemantauan keselamatan anjungan dan riser perlu memperhatikan fase "
        "pasang surut di Celah Sibutu serta perkiraan waktu tiba gelombang ke lokasi operasi."
    )
    st.write(ringkasan)
    st.caption(f"Jumlah kata: {len(ringkasan.split())} kata (batas maksimal 300 kata)")

with t2:
    fig_map = go.Figure()
    fig_map.add_trace(go.Scatter(
        x=[118.0, 121.0, 121.0, 118.0, 118.0],
        y=[2.0, 2.0, 5.0, 5.0, 2.0],
        mode="lines",
        name="Batas Domain (118–121° BT, 2–5° LU)",
    ))
    fig_map.add_trace(go.Scatter(
        x=[119.45, 118.40],
        y=[4.75, 3.30],
        mode="markers+text",
        text=["Celah Sibutu", "Anjungan Kaltara"],
        textposition="top center",
        marker=dict(size=10),
        name="Titik Acuan",
    ))
    fig_map.update_layout(
        xaxis_title="Bujur (°BT)",
        yaxis_title="Lintang (°LU)",
        xaxis=dict(range=[117.5, 121.5]),
        yaxis=dict(range=[1.5, 5.5]),
        height=420,
    )
    st.plotly_chart(fig_map, use_container_width=True)

with t3:
    if n2_df is not None and {"z_m", "n2_s2"}.issubset(n2_df.columns):
        fig_n2 = go.Figure(go.Scatter(x=n2_df["n2_s2"], y=n2_df["z_m"], mode="lines", name="N²"))
        fig_n2.update_yaxes(autorange="reversed", title="Kedalaman (m)")
        fig_n2.update_xaxes(title="N² (s⁻²)")
        st.plotly_chart(fig_n2, use_container_width=True)
    else:
        st.write("Menunggu berkas `profile_n2.csv` dan `timeseries.csv` setelah data D6, D7, dan D9 diolah.")

with t4:
    st.table(pd.DataFrame([
        {"Hitungan B3": "1. Kecepatan fase mode-1 c1 (m/s)", "Prediksi H3": "Kunci di H3", "Hasil Data": b3.get("1_c1_mode1_ms") if b3 else "Menunggu data"},
        {"Hitungan B3": "2. Kecepatan dari citra SAR/sunglint (m/s)", "Prediksi H3": "Kunci di H3", "Hasil Data": b3.get("2_c_image_ms") if b3 else "Menunggu data"},
        {"Hitungan B3": "3. Rasio kemiringan karakteristik vs dasar Sibutu", "Prediksi H3": "Kunci di H3", "Hasil Data": b3.get("3_ratio_M2_to_topo") if b3 else "Menunggu data"},
        {"Hitungan B3": "4. Termoklin musiman & Ekman pumping w_E", "Prediksi H3": "Kunci di H3", "Hasil Data": b3.get("4_ekman_pumping_wE_ms") if b3 else "Menunggu data"},
        {"Hitungan B3": "5. Orde arus orbital gelombang internal (m/s)", "Prediksi H3": "Kunci di H3", "Hasil Data": b3.get("5_orbital_velocity_ms") if b3 else "Menunggu data"},
    ]))

with t5:
    st.markdown("**Putusan awal:** **Salah** (lonjakan arus 10–30 menit saat angin tenang terkait propagasi gelombang internal dari Celah Sibutu, bukan sekadar arus pasut biasa yang tercatat di tabel pasut permukaan).")
    st.write("Lengkapi 2–3 bukti tertaut ke peta paket gelombang, deret waktu/profil N², dan waktu tiba setelah data terolah.")

with t6:
    c1 = st.slider("Kecepatan fase c1 (m/s)", 0.5, 4.0, 2.0, 0.05)
    h1 = st.slider("Kedalaman lapisan atas / termoklin h1 (m)", 20.0, 250.0, 100.0, 5.0)
    eta = st.slider("Amplitudo gelombang η_max (m)", 5.0, 150.0, 50.0, 5.0)
    jarak_km = st.slider("Jarak Celah Sibutu ke anjungan (km)", 50.0, 350.0, 180.0, 10.0)
    st.metric("Orde arus orbital u_orb ~ c1·η_max/h1 (m/s)", f"{(c1 * eta) / h1:.2f} m/s")
    st.metric("Estimasi waktu tempuh L/c1 (jam)", f"{(jarak_km * 1000.0) / c1 / 3600.0:.2f} jam")

with t7:
    st.write("Isi jawaban kuantitatif skenario tambahan H8 menggunakan kerangka yang sama setelah skenario keluar.")

with t8:
    meta_fp = Path("metadata_log.csv")
    if meta_fp.exists() and meta_fp.stat().st_size > 0:
        st.dataframe(pd.read_csv(meta_fp), use_container_width=True)
    st.write("Domain 118°–121° BT, 2°–5° LU. Lengkapi tanggal unduh, versi, keterbatasan, dan pembagian kerja 4 anggota.")
