import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# Config Halaman
st.set_page_config(page_title="Simulasi Neraca Bank", layout="wide")

st.title("🏦 Simulasi Neraca Bank Interaktif")
st.write("Ubah parameter di sidebar untuk melihat perubahan pada struktur Neraca dan Rasio Utama Bank.")

# ==================== SIDEBAR: INPUT PARAMETER ====================
st.sidebar.header("⚙️ Komponen Neraca (dalam Miliar Rp)")

# 1. Liabilitas & Ekuitas
st.sidebar.subheader("1. Sumber Dana (Liabilitas & Ekuitas)")
dpk = st.sidebar.number_input("Dana Pihak Ketiga (DPK / Tabungan-Deposito)", value=1000, step=50)
pinjaman_diterima = st.sidebar.number_input("Pinjaman dari Bank Lain / BI", value=100, step=10)
modal = st.sidebar.number_input("Modal Sendiri (Ekuitas)", value=200, step=10)

total_pasiva = dpk + pinjaman_diterima + modal

# 2. Aset
st.sidebar.subheader("2. Penyaluran Dana (Aset)")
st.sidebar.caption(f"Total Dana Tersedia (Pasiva): **Rp {total_pasiva:,} M**")

kredit = st.sidebar.slider("Kredit yang Disalurkan", min_value=0, max_value=total_pasiva, value=750, step=25)
surat_berharga = st.sidebar.slider("Surat Berharga (SBN / SRBI)", min_value=0, max_value=total_pasiva - kredit, value=300, step=25)

# Sisa dana otomatis masuk Kas/GWM
kas_gwm = total_pasiva - (kredit + surat_berharga)

# Parameter Risiko Tambahan
st.sidebar.subheader("3. Asumsi Risiko")
npl_pct = st.sidebar.slider("Persentase Kredit Bermasalah (NPL %)", 0.0, 10.0, 2.5, 0.5)

# ==================== KALKULASI RASIO ====================
ldr = (kredit / dpk) * 100 if dpk > 0 else 0
car = (modal / (kredit * 0.8 + surat_berharga * 0.2)) * 100 if (kredit * 0.8 + surat_berharga * 0.2) > 0 else 0
npl_nominal = kredit * (npl_pct / 100)

# ==================== TAMPILAN UTAMA ====================

# Metric Cards
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Aset / Pasiva", f"Rp {total_pasiva:,} M")
col2.metric("LDR (Loan to Deposit Ratio)", f"{ldr:.1f}%", help="Target ideal BI: 84% - 94%")
col3.metric("NPL Nominal", f"Rp {npl_nominal:.1f} M", f"{npl_pct}%", delta_color="inverse")
col4.metric("Estimasi CAR", f"{car:.1f}%", help="Batas aman minimum biasanya 8-12%")

st.markdown("---")

# Tampilan Neraca (Dua Kolom: Aktiva vs Pasiva)
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("📊 ASET (Aktiva)")
    df_aset = pd.DataFrame({
        "Komponen Aset": ["Kas & GWM (BI)", "Surat Berharga", "Kredit Disalurkan"],
        "Nilai (Rp M)": [kas_gwm, surat_berharga, kredit]
    })
    st.dataframe(df_aset, use_container_width=True)
    
    # Chart Aset
    fig_aset = go.Figure(data=[go.Pie(labels=df_aset["Komponen Aset"], values=df_aset["Nilai (Rp M)"], hole=.4)])
    fig_aset.update_layout(title_text="Komposisi Aset")
    st.plotly_chart(fig_aset, use_container_width=True)

with right_col:
    st.subheader("📊 LIABILITAS & EKUITAS (Pasiva)")
    df_pasiva = pd.DataFrame({
        "Komponen Pasiva": ["DPK (Simpanan Nasabah)", "Pinjaman Lain", "Modal / Ekuitas"],
        "Nilai (Rp M)": [dpk, pinjaman_diterima, modal]
    })
    st.dataframe(df_pasiva, use_container_width=True)
    
    # Chart Pasiva
    fig_pasiva = go.Figure(data=[go.Pie(labels=df_pasiva["Komponen Pasiva"], values=df_pasiva["Nilai (Rp M)"], hole=.4)])
    fig_pasiva.update_layout(title_text="Komposisi Pasiva")
    st.plotly_chart(fig_pasiva, use_container_width=True)

# Catatan Analisis Singkat
st.info(f"""
💡 **Analisis Singkat:**
- **Likuiditas:** Bank memiliki kas/GWM sebesar **Rp {kas_gwm:,} M** ({kas_gwm/total_pasiva*100:.1f}% dari total aset).
- **Efisiensi Intermediasi (LDR):** Angka LDR saat ini **{ldr:.1f}%**. {'LDR terlalu tinggi, waspada likuiditas!' if ldr > 95 else ('LDR ideal.' if ldr >= 80 else 'LDR rendah, dana belum tersalurkan optimal.')}
""")

st.markdown("---")

# ==================== GLOSARIUM ISTILAH ====================
with st.expander("📖 Glosarium & Penjelasan Istilah Finansial", expanded=False):
    st.markdown("""
    ### 1. Komponen Neraca Bank
    * **Aset (Aktiva):** Penggunaan dana yang dimiliki oleh bank. Terdiri atas kas, Giro Wajib Minimal (GWM), investasi surat berharga, dan penyaluran kredit.
    * **Liabilitas (Kewajiban):** Kewajiban pembayaran bank kepada pihak luar, seperti simpanan nasabah (DPK) atau pinjaman dari bank lain/Bank Indonesia.
    * **Ekuitas (Modal):** Modal bersih milik pemilik bank yang terdiri dari modal disetor dan akumulasi laba ditahan.
    * **Dana Pihak Ketiga (DPK):** Dana yang dihimpun bank dari masyarakat (nasabah), meliputi Giro, Tabungan, dan Deposito Berjangka.
    * **Giro Wajib Minimal (GWM):** Simpanan minimum yang wajib dipelihara oleh bank umum dalam bentuk saldo giro di Bank Indonesia sebagai bentuk instrumen likuiditas dan kebijakan moneter.
    * **Surat Berharga (SBN / SRBI):** Penempatan dana cadangan likuiditas bank dalam instrumen surat utang negara atau instrumen moneter Bank Indonesia yang menghasilkan imbal hasil (*yield*).

    ---

    ### 2. Rasio Keuangan & Indikator Risiko
    * **Loan to Deposit Ratio (LDR):** Rasio untuk mengukur tingkat efisiensi penyaluran kredit dibanding DPK yang dihimpun.
      $$\text{LDR} = \frac{\text{Total Kredit Disalurkan}}{\text{Total DPK}} \times 100\%$$
      *Target ideal regulator umumnya berkisar antara **84% – 94%**.*

    * **Non-Performing Loan (NPL):** Rasio kredit bermasalah atau kredit macet (pembayaran angsuran terhambat > 90 hari).
      $$\text{NPL} = \frac{\text{Kredit Bermasalah}}{\text{Total Kredit Disalurkan}} \times 100\%$$
      *Batas aman regulasi OJK biasanya maksimal **5%**.*

    * **Capital Adequacy Ratio (CAR):** Rasio kecukupan modal untuk mengukur kemampuan modal bank dalam menyerap risiko kerugian (misal akibat kredit macet).
      $$\text{CAR} = \frac{\text{Modal (Ekuitas)}}{\text{Aset Tertimbang Menurut Risiko (ATMR)}} \times 100\%$$
      *Batas aman minimum biasanya **8% – 12%** tergantung profil risiko bank.*
    """)

# ==================== FOOTER ====================
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray; font-size: 11px;'>"
    "dikembangkan oleh Yuhka Sundaya, Ekonomi Pembangunan Unisba | 2026"
    "</div>",
    unsafe_allow_html=True
)
