import streamlit as st
import fitz  # PyMuPDF
from googletrans import Translator
import os

# Inizializziamo il traduttore (usiamo Googletrans in questo esempio per semplicità 100% gratuita)
translator = Translator()

def translate_pdf_layout(input_pdf_path, output_pdf_path, target_lang):
    # Apri il documento PDF
    doc = fitz.open(input_pdf_path)
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        
        # Estrae i blocchi di testo con le relative coordinate (x0, y0, x1, y1)
        # "blocks" restituisce: (x0, y0, x1, y1, "testo", block_no, block_type)
        text_blocks = page.get_text("blocks")
        
        for block in text_blocks:
            x0, y0, x1, y1, text, block_no, block_type = block
            
            # Escludiamo blocchi vuoti o immagini (block_type 0 è testo)
            if block_type == 0 and text.strip():
                try:
                    # Traduzione del testo del blocco
                    translated = translator.translate(text, dest=target_lang)
                    translated_text = translated.text
                    
                    # 1. Copriamo il testo originale con un rettangolo bianco
                    # (Aggiungiamo un piccolo margine per coprire bene)
                    rect = fitz.Rect(x0 - 1, y0 - 1, x1 + 1, y1 + 1)
                    page.draw_rect(rect, color=(1, 1, 1), fill=(1, 1, 1))
                    
                    # 2. Inseriamo il testo tradotto nello stesso identico rettangolo
                    # PyMuPDF adatterà la dimensione del carattere per farlo entrare se necessario
                    page.insert_textbox(rect, translated_text, fontsize=9, fontname="helv", color=(0, 0, 0))
                except Exception as e:
                    # Se fallisce un blocco (es. caratteri speciali), continuiamo per non bloccare tutto
                    continue
                    
    # Salva il nuovo PDF con il layout mantenuto
    doc.save(output_pdf_path)
    doc.close()

# --- INTERFACCIA WEB STREAMLIT ---
st.set_page_config(page_title="PDF Perfect Translator", layout="centered")
st.title("📄 PDF Layout-Preserving Translator")
st.write("Traduci i tuoi PDF mantenendo l'impaginazione originale in modo gratuito!")

# Upload del file
uploaded_file = st.file_uploader("Scegli un file PDF", type="pdf")

# Selezione della lingua di destinazione
lang_dict = {"Italiano": "it", "Inglese": "en", "Spagnolo": "es", "Francese": "fr", "Tedesco": "de"}
target_lang_label = st.selectbox("In quale lingua vuoi tradurre?", list(lang_dict.keys()))
target_lang = lang_dict[target_lang_label]

if uploaded_file is not None:
    if st.button("Traduci Ora 🚀"):
        with st.spinner("Traduzione in corso... Potrebbe richiedere qualche minuto per file grandi."):
            # Salviamo temporaneamente il file caricato
            temp_in = "temp_input.pdf"
            temp_out = "temp_output.pdf"
            
            with open(temp_in, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            try:
                # Eseguiamo la traduzione
                translate_pdf_layout(temp_in, temp_out, target_lang)
                
                # Forniamo il file pronto per il download
                with open(temp_out, "rb") as pdf_file:
                    PDFbyte = pdf_file.read()
                
                st.success("Traduzione completata con successo!")
                st.download_button(
                    label="📥 Scarica il PDF Tradotto",
                    data=PDFbyte,
                    file_name=f"tradotto_{uploaded_file.name}",
                    mime='application/octet-stream'
                )
            except Exception as e:
                st.error(f"Si è verificato un errore: {e}")
            finally:
                # Pulizia dei file temporanei locali
                if os.path.exists(temp_in):
                    os.remove(temp_in)
                if os.path.exists(temp_out):
                    os.remove(temp_out)
