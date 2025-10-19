import streamlit as st
import pandas as pd

# --- PAGE CONFIG ---
st.set_page_config(layout="wide")

# --- HEADER ---
col1, col2 = st.columns([1, 5])
with col1:
    st.image("https://ntb.bpk.go.id/wp-content/uploads/2023/11/kab-lobar.png", width=100)
with col2:
    st.markdown("<h1 style='text-align: center; vertical-align: middle;'>ANALISA BARANG DAN JASA DINAS PERTANIAN LOMBOK BARAT</h1>", unsafe_allow_html=True)

st.markdown("---")

# --- DATA LOADING & CLEANING ---
@st.cache_data(ttl=10)
def load_and_clean_data(sheet_url):
    try:
        csv_url = sheet_url.replace("/edit?usp=drive_link", "/export?format=csv")
        # 1. Skip the top 8 messy rows
        # 2. Read without a header
        df_raw = pd.read_csv(csv_url, header=None, skiprows=8)

        # 3. Select only the columns that seem to contain the data (0, 1, 5)
        df_select = df_raw[[0, 1, 5]].copy()

        # 4. Assign proper column names
        df_select.columns = ['Category', 'Pagu Anggaran', 'Realisasi']

        # 5. Drop rows where 'Category' is NaN (these are the blank rows in the sheet)
        df_clean = df_select.dropna(subset=['Category'])

        # 6. Clean the number columns
        #    - Convert to string, remove '.', replace ',' with '.', then convert to numeric
        for col in ['Pagu Anggaran', 'Realisasi']:
            df_clean[col] = df_clean[col].astype(str).str.replace('.', '', regex=False).str.replace(',', '.', regex=False)
            df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce').fillna(0)

        return df_clean

    except Exception as e:
        st.error(f"Gagal memuat atau memproses data. Error: {e}")
        st.info("Pastikan struktur data di sheet tidak berubah drastis dan sheet masih dapat diakses publik.")
        return None

# --- Main execution ---
google_sheet_url = "https://docs.google.com/spreadsheets/d/1HrcReS9fHohnWzptsILGsaW01Mt55LSPaf44Lq8-A2Q/edit?usp=drive_link"
df = load_and_clean_data(google_sheet_url)

if df is None or df.empty:
    st.error("Gagal memuat data. Silakan periksa kembali Google Sheet Anda.")
    st.stop()

# --- DATA PROCESSING ---
df['Realisasi (%)'] = (df['Realisasi'] / df['Pagu Anggaran']).replace([float('inf'), -float('inf')], 0) # Avoid division by zero errors
df['Selisih'] = df['Pagu Anggaran'] - df['Realisasi']

# --- DISPLAY DATA ---
st.header("Data Anggaran")
st.dataframe(df)

st.header("Visualisasi Anggaran")
col_vis1, col_vis2 = st.columns(2)

with col_vis1:
    st.subheader("Pagu Anggaran per Kategori")
    st.bar_chart(df.set_index('Category')['Pagu Anggaran'])

with col_vis2:
    st.subheader("Realisasi Anggaran per Kategori")
    st.bar_chart(df.set_index('Category')['Realisasi'])

st.header("Analisis Tambahan")

# Calculate totals
total_pagu = df['Pagu Anggaran'].sum()
total_realisasi = df['Realisasi'].sum()
total_persentase = (total_realisasi / total_pagu) * 100 if total_pagu > 0 else 0

# Display metrics
col_metric1, col_metric2 = st.columns(2)
with col_metric1:
    st.metric(label="Total Pagu Anggaran", value=f"Rp {total_pagu:,.2f}")
with col_metric2:
    st.metric(label="Total Realisasi Anggaran", value=f"Rp {total_realisasi:,.2f}", delta=f"{total_persentase:.2f}% dari Total Pagu")

st.subheader("Selisih Anggaran (Pagu - Realisasi)")
st.dataframe(df[['Category', 'Pagu Anggaran', 'Realisasi', 'Selisih']])