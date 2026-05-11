import streamlit as st
import pandas as pd
from collections import Counter

st.set_page_config(page_title="Smart 4D Analyzer", layout="wide")

st.title("🤖 Smart 4D Analyzer (Siklus & Deviasi)")
st.markdown("---")

# --- SIDEBAR: INPUT DATA ---
st.sidebar.header("Data & Konfigurasi")
data_input = st.sidebar.text_area("Input History 4D:", height=300, placeholder="Masukkan ribuan baris angka di sini...")
jumlah_angka = st.sidebar.slider("Angka per Posisi (Pola Tarung)", 1, 6, 5)

def hitung_skor_cerdas(df, kolom):
    # 1. Hitung Frekuensi (Siklus)
    counts = Counter(df[kolom])
    total_data = len(df)
    
    # 2. Hitung 'Gap' (Deviasi) - Kapan terakhir kali muncul
    last_appearance = {}
    for i in range(10):
        str_i = str(i)
        try:
            # Cari baris terakhir dimana angka i muncul
            last_idx = df[df[kolom] == str_i].index[-1]
            gap = total_data - last_idx
        except:
            gap = total_data # Jika tidak pernah muncul, kasih gap maksimal
        last_appearance[str_i] = gap

    # 3. Logika Scoring (Siklus + Deviasi)
    # Skor tinggi jika: Frekuensi tinggi ATAU Gap sangat besar (angka dingin yang mau meledak)
    skor_final = {}
    for i in range(10):
        str_i = str(i)
        fret = counts.get(str_i, 0)
        gap = last_appearance[str_i]
        
        # RUMUS: (Frekuensi * 1.5) + (Gap * 0.8) 
        # Memberi bobot pada angka yang sering keluar dan angka yang sudah lama 'bolos'
        skor_final[str_i] = (fret * 1.5) + (gap * 0.8)
    
    # Urutkan berdasarkan skor tertinggi
    sorted_skor = sorted(skor_final.items(), key=lambda x: x[1], reverse=True)
    return [item[0] for item in sorted_skor]

# --- PROSES DATA ---
if data_input:
    list_angka = [a.strip() for a in data_input.split('\n') if len(a.strip()) == 4]
    
    if list_angka:
        df = pd.DataFrame([list(a) for a in list_angka], columns=['AS', 'COP', 'KEPALA', 'EKOR'])
        
        # Hitung dengan Algoritma Otomatis
        as_pred = hitung_skor_cerdas(df, 'AS')[:jumlah_angka]
        cop_pred = hitung_skor_cerdas(df, 'COP')[:jumlah_angka]
        kep_pred = hitung_skor_cerdas(df, 'KEPALA')[:jumlah_angka]
        eko_pred = hitung_skor_cerdas(df, 'EKOR')[:jumlah_angka]

        # --- TAMPILAN POLA TARUNG ---
        st.subheader("🎯 Prediksi Pola Tarung (Smart Algorithm)")
        st.caption("Analisis otomatis berdasarkan keseimbangan angka panas dan angka yang sudah lama absen.")
        
        col1, col2, col3, col4 = st.columns(4)
        col1.info(f"**AS**\n\n# {' '.join(sorted(as_pred))}")
        col2.info(f"**COP**\n\n# {' '.join(sorted(cop_pred))}")
        col3.info(f"**KEPALA**\n\n# {' '.join(sorted(kep_pred))}")
        col4.info(f"**EKOR**\n\n# {' '.join(sorted(eko_pred))}")

        st.markdown("---")

        # --- TAMPILAN BBFS ---
        st.subheader("🎲 BBFS 6 Digit (Siklus Terkuat)")
        
        # Gabungkan semua posisi untuk BBFS
        all_numbers = []
        for col in ['AS', 'COP', 'KEPALA', 'EKOR']:
            all_numbers.extend(hitung_skor_cerdas(df, col)[:3]) # Ambil top 3 tiap posisi
        
        # Ambil 6 yang paling dominan dari hasil filter tiap posisi
        counts_bbfs = Counter(all_numbers)
        final_bbfs = [item[0] for item in counts_bbfs.most_common(6)]
        
        st.success(f"**Rekomendasi BBFS:** {', '.join(sorted(final_bbfs))}")
        
        # Insight
        with st.expander("Lihat Detail Analisis"):
            st.write("Algoritma ini memberikan bobot lebih pada angka yang memiliki 'tekanan' tinggi untuk keluar berdasarkan jarak (gap) terakhir kali muncul.")

    else:
        st.error("Data tidak valid. Masukkan format 4 angka per baris.")
else:
    st.info("Silahkan masukkan history angka di sidebar untuk memulai analisa.")
