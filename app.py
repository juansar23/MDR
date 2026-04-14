import streamlit as st
import pandas as pd
import zipfile
import io
import os

# Configuración visual
st.set_page_config(page_title="Extractor ITA", page_icon="📸")

st.title("📸 Extractor de Fotos Streetview")
st.info("Sube el ZIP y el Excel para filtrar las fotos automáticamente.")

# --- CARGA DE ARCHIVOS ---
with st.sidebar:
    st.header("Configuración")
    archivo_zip = st.file_uploader("1. Archivo ZIP (Fotos)", type=["zip"])
    archivo_excel = st.file_uploader("2. Archivo Excel (IDs)", type=["xlsx", "xls"])

if archivo_zip and archivo_excel:
    try:
        # 1. Leer el Excel
        df = pd.read_excel(archivo_excel)
        columnas = df.columns.tolist()
        col_seleccionada = st.selectbox("Selecciona la columna con los IDs:", columnas)
        
        # 2. Limpiar lista de IDs
        ids_raw = df[col_seleccionada].astype(str).unique().tolist()
        fotos_buscadas = {f if f.lower().endswith('.jpg') else f"{f}.jpg" for f in ids_raw}
        
        st.write(f"🔍 Buscando **{len(fotos_buscadas)}** fotos en el archivo...")

        if st.button("🚀 Generar ZIP para Descargar"):
            buffer_salida = io.BytesIO()
            progreso = st.progress(0)
            status = st.empty()
            
            with zipfile.ZipFile(archivo_zip, 'r') as z_in:
                # Mapeo rápido de nombres de archivo
                nombres_en_zip = z_in.namelist()
                mapa_nombres = {os.path.basename(f): f for f in nombres_en_zip}
                
                with zipfile.ZipFile(buffer_salida, 'w', zipfile.ZIP_DEFLATED) as z_out:
                    encontrados = 0
                    total = len(fotos_buscadas)
                    
                    for i, nombre_foto in enumerate(fotos_buscadas):
                        if nombre_foto in mapa_nombres:
                            ruta_original = mapa_nombres[nombre_foto]
                            # Leemos y escribimos directamente para ahorrar RAM
                            z_out.writestr(nombre_foto, z_in.read(ruta_original))
                            encontrados += 1
                        
                        # Actualizar barra cada 10 fotos para no ralentizar
                        if i % 10 == 0:
                            progreso.progress((i + 1) / total)
                            status.text(f"Procesando: {nombre_foto}")

            progreso.progress(1.0)
            status.success(f"✅ ¡Completado! Encontradas {encontrados} de {total} fotos.")
            
            # Botón de descarga
            st.download_button(
                label="📥 DESCARGAR FOTOS FILTRADAS",
                data=buffer_salida.getvalue(),
                file_name="fotos_extraidas_ita.zip",
                mime="application/zip"
            )

    except Exception as e:
        st.error(f"Hubo un error: {e}")
else:
    st.warning("👈 Por favor, carga los archivos en la barra lateral para comenzar.")
