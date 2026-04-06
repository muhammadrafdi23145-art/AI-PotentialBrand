import streamlit as st
import requests
import pandas as pd

# Konfigurasi Tampilan Halaman
st.set_page_config(page_title="Modest Fashion Leads Scraper", page_icon="👗", layout="wide")

st.title("Mesin Pencari Prospek Brand Fashion Muslim")
st.markdown("Cari data toko fisik brand busana muslim/hijab (terfilter ketat dari Bank/Restoran) lengkap dengan link cek omzet Shopee dan followers IG.")

# Fungsi Penarik Data
def cari_brand_fashion(kota):
    overpass_url = "http://overpass-api.de/api/interpreter"
    
    # Kumpulan kata kunci brand & jenis pakaian
    database_brand = "Hijab|Muslim|Gamis|Syari|Modest|Rabbani|Zoya|Elzatta|Shafira|Mezora|Dian Pelangi|Ria Miranda|Kami|Vanilla|Buttonscarves|Keke|Nibras|Alila|Dannis|Ethica|Mutif|Rauna"
    
    # KUERI SUPER KETAT: Wajib memiliki tag shop=clothes ATAU shop=boutique
    overpass_query = f"""
    [out:json][timeout:90];
    area[name~"{kota}", i]->.searchArea;
    (
      node["shop"~"clothes|boutique"]["name"~"{database_brand}", i](area.searchArea);
      way["shop"~"clothes|boutique"]["name"~"{database_brand}", i](area.searchArea);
    );
    out center;
    """
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    try:
        response = requests.get(overpass_url, params={'data': overpass_query}, headers=headers)
        if response.status_code != 200:
            return None
            
        data = response.json()
        daftar_brand = []
        
        for element in data.get('elements', []):
            tags = element.get('tags', {})
            
            nama = tags.get('name', '-')
            if nama == '-': continue
                
            jalan = tags.get('addr:street', '')
            nomor = tags.get('addr:housenumber', '')
            alamat_lengkap = f"{jalan} {nomor}".strip()
            if alamat_lengkap == "": alamat_lengkap = "-"
                
            telepon = tags.get('phone', tags.get('contact:phone', '-'))
            
            # Rakit URL Intelligence
            nama_format_url = nama.replace(" ", "+")
            link_shopee = f"https://shopee.co.id/search?keyword={nama_format_url}"
            link_ig_dork = f"https://www.google.com/search?q=site:instagram.com+%22{nama_format_url}%22+%22k+followers%22"
            
            daftar_brand.append({
                "Nama Toko / Brand": nama,
                "Kota": kota.upper(),
                "Alamat Fisik": alamat_lengkap,
                "Telepon / WA": telepon,
                "Link Cek Shopee": link_shopee,
                "Link Cek IG": link_ig_dork
            })
            
        df = pd.DataFrame(daftar_brand)
        if not df.empty:
            df = df.drop_duplicates(subset=['Nama Toko / Brand']).reset_index(drop=True)
        return df
        
    except Exception as e:
        return None

# ==========================================
# TAMPILAN USER INTERFACE (UI)
# ==========================================

# Kolom Input
target_kota = st.text_input("Ketik Nama Kota (Contoh: Kota Bandung, Jakarta Selatan, Surabaya):")

# Tombol Eksekusi
if st.button("🔍 Cari Data Brand Fashion"):
    if target_kota.strip() == "":
        st.warning("Silakan ketik nama kota terlebih dahulu!")
    else:
        # ANIMASI LOADING
        with st.spinner(f"Sedang memindai prospek KHUSUS TOKO BAJU & BUTIK di {target_kota.upper()}... Mohon tunggu."):
            hasil_df = cari_brand_fashion(target_kota)
        
        # PROSES SETELAH LOADING SELESAI
        if hasil_df is not None and not hasil_df.empty:
            st.success(f"BERHASIL! Menemukan {len(hasil_df)} prospek Brand Fashion yang relevan.")
            
            # Tampilkan Tabel dengan Fitur Link Klik Langsung (Special Streamlit Feature)
            st.dataframe(
                hasil_df,
                column_config={
                    "Link Cek Shopee": st.column_config.LinkColumn("Cek Shopee"),
                    "Link Cek IG": st.column_config.LinkColumn("Cek IG")
                },
                use_container_width=True
            )
            
            # Konversi data ke CSV untuk di-download
            csv = hasil_df.to_csv(index=False, encoding='utf-8-sig').encode('utf-8')
            
            # Tombol Download
            st.download_button(
                label="Download Data (CSV / Excel)",
                data=csv,
                file_name=f"Prospek_Fashion_{target_kota.replace(' ', '_')}.csv",
                mime="text/csv"
            )
        else:
            st.error(f"Maaf, tidak menemukan data butik/brand fashion islami untuk kota: {target_kota}. Coba pastikan penulisan kotanya (Misal: pakai awalan 'Kota ...').")
