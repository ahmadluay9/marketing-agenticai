import streamlit as st
import pandas as pd
from agent import process_competitor_analysis

st.set_page_config(
    page_title="AI Market Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("📊 AI Market Intelligence Agent (Modular)")

sample_data = {
    "competitor_name": ["Slack", "Zoom"],
    "target_audience": ["Startup", "Freelancer"],
    "focus_topic": ["Mahal", "Berat di RAM"]
}
csv_sample = pd.DataFrame(sample_data).to_csv(index=False).encode('utf-8')
st.download_button("⬇️ Download Template CSV", csv_sample, "template.csv", "text/csv")

uploaded_file = st.file_uploader("Upload CSV Anda", type=["csv"])
if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.subheader("📋 Preview Data Upload")
    st.caption(f"Ditemukan **{len(df)} baris** data siap diproses.")
    st.dataframe(df, use_container_width=True)
    st.divider()

    if st.button("🚀 Mulai Analisis AI", type="primary"):
        result_container = st.container()
        final_report = "# LAPORAN LENGKAP\n\n"
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for index, row in df.iterrows():
            comp = row['competitor_name']
            
            status_text.write(f"🔄 Sedang memproses: **{comp}**...")
            
            try:
                # 👇 MEMANGGIL FUNGSI DARI AGENT.PY
                result = process_competitor_analysis(
                    competitor=comp,
                    audience=row['target_audience'],
                    topic=row['focus_topic'],
                )
                
                final_report += str(result) + "\n\n---\n\n"
                
                with result_container:
                    with st.expander(f"✅ Selesai: {comp}", expanded=False):
                        st.markdown(result)
                        
            except Exception as e:
                st.error(f"Gagal di {comp}: {e}")
            
            progress_bar.progress((index + 1) / len(df))
        
        status_text.success("🎉 Analisis Selesai!")
        progress_bar.empty()
        st.divider()

        st.subheader("📝 Preview Laporan Akhir")        
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown("Berikut adalah hasil gabungan analisis semua kompetitor:")
        with col2:
            st.download_button(
                label="⬇️ Download Laporan (.md)", 
                data=final_report, 
                file_name="Laporan_Market_Intelligence.md",
                mime="text/markdown",
                type="primary"
            )

        with st.container(border=True):
            st.markdown(final_report)