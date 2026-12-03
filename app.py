import hashlib

import streamlit as st

st.set_page_config(page_title="فحص سلامة الملفات", page_icon="🔎")
st.title("فحص سلامة الملفات")
st.write("اختر الملف الأصلي ونسخة المقارنة لحساب بصمة SHA-256 لكل ملف.")

original = st.file_uploader("الملف الأصلي")
comparison = st.file_uploader("نسخة المقارنة")

if original is not None and comparison is not None:
    original_hash = hashlib.sha256(original.getvalue()).hexdigest()
    comparison_hash = hashlib.sha256(comparison.getvalue()).hexdigest()

    if original_hash == comparison_hash:
        st.success("المحتوى متطابق")
    else:
        st.warning("المحتوى مختلف")

    st.write("بصمة الملف الأصلي")
    st.code(original_hash)
    st.write("بصمة نسخة المقارنة")
    st.code(comparison_hash)
