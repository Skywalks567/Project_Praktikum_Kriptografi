# Project Praktikum Kriptogafi - Affine Cipher
# Dibuat oleh:
# - Muhammad Hafizh Fenaldi         140810230006
# - Muhammad Zahran Muntazar        140810230014
# - Raymond Frans Dodi Situmorang   140810230030

import streamlit as st
import math
import pandas as pd
import re

st.set_page_config(
    page_title="Affine Cipher Lab",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

def init_style():
    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Poppins:wght@300;400;600&display=swap');

        .stApp {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            font-family: 'Poppins', sans-serif;
            color: #e2e8f0;
        }
        
        h1, h2, h3 { color: #38bdf8; font-weight: 600; }

        .stTextArea textarea, .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] {
            background-color: #0f172a !important; 
            color: #ffffff !important;
            border: 1px solid #475569;
            border-radius: 8px;
        }
        
        .stButton>button {
            background: linear-gradient(90deg, #3b82f6 0%, #2563eb 100%);
            color: white; border: none; border-radius: 8px; padding: 0.6rem 1.2rem;
            transition: all 0.3s ease;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        }
        .stButton>button:hover {
            transform: scale(1.02); box-shadow: 0 0 15px rgba(59, 130, 246, 0.6);
        }

        .glass-container {
            background: rgba(30, 41, 59, 0.6);
            backdrop-filter: blur(12px);
            border-radius: 16px;
            border: 1px solid rgba(255, 255, 255, 0.08);
            padding: 24px; margin-bottom: 20px;
        }

        [data-testid="stDataFrame"] { width: 100%; }
        .stDataFrame div[role="columnheader"], .stDataFrame div[role="gridcell"] {
            text-align: center !important; justify-content: center !important;
        }
    </style>
    """, unsafe_allow_html=True)

init_style()

def style_center(df):
    return df.style.set_properties(**{
        'text-align': 'center', 
        'vertical-align': 'middle'
    }).set_table_styles([
        {'selector': 'th', 'props': [('text-align', 'center')]},
        {'selector': 'td', 'props': [('text-align', 'center')]}
    ])

def mod_inverse(a, m):
    a = a % m
    if math.gcd(a, m) != 1: return None
    for x in range(1, m):
        if (a * x) % m == 1: return x
        
    return None

def style_center(df):
    return df.style.set_properties(**{
        'text-align': 'center', 
        'vertical-align': 'middle'
    }).set_table_styles([
        {'selector': 'th', 'props': [('text-align', 'center')]},
        {'selector': 'td', 'props': [('text-align', 'center')]}
    ])

def encrypt_text(text, a, b):
    result = ''
    details = []
    
    for ch in text.upper():
        if 'A' <= ch <= 'Z':
            x = ord(ch) - ord('A')
            calc_val = (a * x + b)
            cipher_val = calc_val % 26
            cipher_char = chr(cipher_val + ord('A'))
            
            result += cipher_char
            details.append({
                "Char": ch, "Val (x)": x,
                "Rumus": f"({a}*{x}) + {b}",
                "Mod 26": cipher_val, "Cipher": cipher_char
            })
        else:
            result += ch
            details.append({"Char": ch, "Val (x)": "-", "Rumus": "-", "Mod 26": "-", "Cipher": ch})
            
    return result, pd.DataFrame(details)

def decrypt_text(cipher, a, b):
    a_inv = mod_inverse(a, 26)
    if a_inv is None: return None, None
    
    result = ''
    details = []
    
    for ch in cipher.upper():
        if 'A' <= ch <= 'Z':
            y = ord(ch) - ord('A')
            calc_val = a_inv * (y - b)
            plain_val = calc_val % 26
            plain_char = chr(plain_val + ord('A'))
            
            result += plain_char
            details.append({
                "Cipher": ch, "Val (y)": y,
                "Rumus": f"{a_inv} * ({y}-{b})",
                "Mod 26": plain_val, "Plain": plain_char
            })
        else:
            result += ch
            details.append({"Cipher": ch, "Val (y)": "-", "Rumus": "-", "Mod 26": "-", "Plain": ch})
            
    return result, pd.DataFrame(details)

def encrypt_bytes(data, a, b):
    return bytes([(a * byte + b) % 256 for byte in data])

def decrypt_bytes(data, a, b):
    a_inv = mod_inverse(a, 256)
    if a_inv is None: return None
    return bytes([(a_inv * (byte - b)) % 256 for byte in data])

def preview_bytes(data_bytes, a, b, mode='encrypt'):
    limit = 10
    chunk = data_bytes[:limit]
    details = []
    a_inv = mod_inverse(a, 256) if mode == 'decrypt' else None

    for i, byte_val in enumerate(chunk):
        if mode == 'encrypt':
            res_val = (a * byte_val + b) % 256
            details.append({
                "Byte": i, "In (Hex)": f"{byte_val:02X}",
                "Rumus": f"({a}*{byte_val})+{b}",
                "Out (Dec)": res_val, "Out (Hex)": f"{res_val:02X}"
            })
        else:
            if a_inv is None: return pd.DataFrame()
            res_val = (a_inv * (byte_val - b)) % 256
            details.append({
                "Byte": i, "In (Hex)": f"{byte_val:02X}",
                "Rumus": f"{a_inv}*({byte_val}-{b})",
                "Out (Dec)": res_val, "Out (Hex)": f"{res_val:02X}"
            })
            
    return pd.DataFrame(details)

with st.sidebar:
    st.title("⚙️ Konfigurasi Kunci")
    col_k1, col_k2 = st.columns(2)
    
    with col_k1: a = st.number_input("Kunci a (Ganjil)", 1, 255, 5)
    with col_k2: b = st.number_input("Kunci b (Shift)", 0, 255, 8)
    
    st.markdown("---")
    
    gcd_text, inv_text = math.gcd(a, 26), mod_inverse(a, 26)
    gcd_file, inv_file = math.gcd(a, 256), mod_inverse(a, 256)

    st.caption("Status Validitas Kunci:")
    
    if gcd_text == 1: st.success(f"✅ Teks (Mod 26): Valid")
    else: st.error("❌ Teks (Mod 26): Invalid")

    if gcd_file == 1: st.success(f"✅ File (Mod 256): Valid")
    else: st.error("❌ File (Mod 256): Invalid")

st.title("🛡️ Affine Cipher Lab")
st.markdown("""
<div class="glass-container">
    <b>Sistem Kriptografi Affine Cipher.</b> Mengamankan data dengan analisis per-byte 
    dan fitur <i>Header Injection</i> untuk menjaga integritas format file.
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["📝 Laboratorium Teks", "📁 Laboratorium File", "📘 Teori & Rumus"])

with tab1:
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Input Data")
        text_input = st.text_area(
            "Plaintext / Ciphertext:", 
            height=150, 
            placeholder="Ketik pesan (Hanya Huruf A-Z)...",
            help="Sistem Modulo 26 hanya menerima huruf alfabet."
        )
        operation = st.radio("Mode:", ["Enkripsi", "Dekripsi"], horizontal=True)
        
    with col2:
        st.subheader("Hasil Analisis") 
        if st.button("Jalankan Proses Teks", use_container_width=True):
            if not text_input.strip(): 
                st.warning("⚠️ Masukkan teks terlebih dahulu.")
            
            elif re.search(r'[^A-Za-z\s\n]', text_input):
                st.error("❌ **Input Error:** Teks mengandung angka atau simbol!")
                st.markdown("""
                <div style="background-color: #7f1d1d; padding: 10px; border-radius: 5px; border: 1px solid #f87171; color: #fecaca; font-size: 0.9em;">
                    <b>Sistem Affine Cipher (Mod 26)</b> secara matematis hanya memetakan huruf A-Z (0-25).<br>
                    Mohon hapus angka, tanda baca, atau simbol khusus dari input Anda.
                </div>
                """, unsafe_allow_html=True)
            
            else:
                if operation == "Enkripsi":
                    if math.gcd(a, 26) != 1: 
                        st.error(f"❌ Kunci a={a} invalid. FPB({a}, 26) harus 1.")
                    else:
                        res, df = encrypt_text(text_input, a, b)
                        st.session_state.update({'res_txt': res, 'df_txt': df, 'op_txt': 'Enkripsi'})
                else:
                    if mod_inverse(a, 26) is None: 
                        st.error(f"❌ Kunci a={a} invalid. Tidak memiliki invers modulo 26.")
                    else:
                        res, df = decrypt_text(text_input, a, b)
                        st.session_state.update({'res_txt': res, 'df_txt': df, 'op_txt': 'Dekripsi'})

    if 'res_txt' in st.session_state:
        st.markdown("---")
        st.success(f"Output {st.session_state['op_txt']}:")
        st.code(st.session_state['res_txt'])
        
        with st.expander("Lihat Detail Perhitungan Matematis"):
            st.dataframe(style_center(st.session_state['df_txt']), use_container_width=True, hide_index=True)

with tab2:
    st.info("ℹ️ Ekstensi file akan disisipkan ke header enkripsi untuk mencegah kerusakan format.")
    
    uploaded_file = st.file_uploader("Upload File", type=None)
    original_ext = ""

    if uploaded_file:
        file_bytes = uploaded_file.read()
        file_name = uploaded_file.name
        
        try:
            if '.' in file_name:
                base_name_input = file_name.rsplit('.', 1)[0]
                original_ext = file_name.rsplit('.', 1)[1]
            else:
                base_name_input = file_name
                original_ext = ""
        except:
            base_name_input = "file"
            original_ext = ""

        c1, c2, c3 = st.columns(3)
        c1.metric("File Name", file_name)
        c2.metric("Type", f".{original_ext}")
        c3.metric("Size", f"{len(file_bytes)} Bytes")

        op_file = st.selectbox("Tindakan", ["Enkripsi File", "Dekripsi File"])

        st.markdown("### ⚙️ Pengaturan Output")
        final_download_name = ""

        if op_file == "Enkripsi File":
            col_name, col_ext = st.columns([3, 1])
            with col_name:
                user_filename = st.text_input("Nama File Baru", value=f"Encrypt_{base_name_input}")
            with col_ext:
                common_exts = ['png', 'jpg', 'jpeg', 'pdf', 'docx', 'xlsx', 'txt', 'zip', 'rar', 'mp4', 'mp3', 'bin', 'py', 'java']
                
                if original_ext not in common_exts: common_exts.insert(0, original_ext)
                else:
                    common_exts.remove(original_ext)
                    common_exts.insert(0, original_ext)

                user_ext = st.selectbox("Ekstensi (Pilih)", options=common_exts, index=0)
            
            final_download_name = f"{user_filename}.{user_ext}"
        else:
            clean_name = base_name_input.replace("SECURE_", "")
            user_filename = st.text_input("Nama File Hasil (Tanpa Ekstensi)", 
                                          value=f"Decrypt_{clean_name}", 
                                          help="Ekstensi otomatis dideteksi dari header file.")
            final_download_name = user_filename 

        with st.expander("🔬 Byte Inspection"):
            if op_file == "Enkripsi File":
                dummy_header = user_ext.encode() + b'\0'
                dummy_data = dummy_header + file_bytes
                mode_prev = 'encrypt'
                st.caption(f"Preview Enkripsi (Header '{user_ext}' + Data).")
            else:
                dummy_data = file_bytes
                mode_prev = 'decrypt'
                st.caption("Preview Dekripsi (Recovery Data).")

            df_prev = preview_bytes(dummy_data, a, b, mode_prev)
            if not df_prev.empty:
                st.dataframe(style_center(df_prev), use_container_width=True, hide_index=True)

        if st.button("🚀 Proses File Sekarang", type="primary", use_container_width=True):
            
            if op_file == "Enkripsi File":
                if math.gcd(a, 256) != 1: st.error("❌ Kunci 'a' harus Ganjil.")
                else:
                    header_payload = original_ext.encode() + b'\0'
                    full_payload = header_payload + file_bytes
                    encrypted_data = encrypt_bytes(full_payload, a, b)
                    
                    st.success(f"✅ Enkripsi Berhasil! Header: .{user_ext}")
                    st.download_button("⬇️ Download File", data=encrypted_data, file_name=final_download_name)
            
            else:
                if mod_inverse(a, 256) is None: st.error("❌ Kunci 'a' Salah.")
                else:
                    decrypted_data = decrypt_bytes(file_bytes, a, b)
                    if decrypted_data:
                        try:
                            sep_idx = decrypted_data.find(b'\0')
                            
                            if sep_idx != -1 and sep_idx < 15:
                                restored_ext = decrypted_data[:sep_idx].decode()
                                real_content = decrypted_data[sep_idx+1:]
                                status_msg = f"Header Ditemukan: .{restored_ext}"
                            else:
                                restored_ext = original_ext.encode()
                                real_content = decrypted_data
                                status_msg = "Header Rusak/Tidak ada injection header"
                            
                            full_restore_name = f"{final_download_name}.{restored_ext}"
                            st.success(f"✅ Dekripsi Berhasil! {status_msg}")
                            st.download_button(f"⬇️ Download ({full_restore_name})", data=real_content, file_name=full_restore_name)
                        except Exception as e: st.error(f"Gagal parsing: {str(e)}")

with tab3:
    st.markdown("""
    ### 📘 Rumus dan Teori Implementasi
    
    **Affine Cipher** memetakan setiap byte $x$ ke nilai baru dengan fungsi linear:
    
    #### 1. Enkripsi
    $$ E(x) = (ax + b) \pmod m $$
    
    #### 2. Dekripsi
    $$ D(x) = a^{-1}(x - b) \pmod m $$

    Dimana $m=26$ untuk Teks dan $m=256$ untuk File.

    #### 3. Implementasi Header Injection
    Agar file hasil enkripsi dapat dikembalikan ke format semula, sistem menyisipkan metadata ekstensi:
    1. Ambil ekstensi dari dropdown (misal `pdf`).
    2. Encode ke bytes + Null Terminator: `b'pdf\x00'`.
    3. Gabungkan dengan data file asli: `[Header] + [File Content]`.
    4. Enkripsi seluruh gabungan data tersebut.
    """)
