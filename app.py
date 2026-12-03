import hashlib
import re
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="File Integrity Checker", page_icon="🔎", layout="centered")
header = st.empty()
language = st.radio("Language / اللغة", ("English", "العربية"), horizontal=True, key="display_language")
is_arabic = language == "العربية"


def t(english, arabic):
    return arabic if is_arabic else english


header.markdown("""
<style>
[data-testid="stMainBlockContainer"] { max-width: 58rem; padding-top: 4.5rem; }
[data-testid="stMainBlockContainer"] :is(h1,h2,h3,p) { text-align: ALIGN; }
[data-testid="stTabs"] [role="tablist"] { direction: DIRECTION; gap: .65rem; }
[data-testid="stTabs"] [role="tab"] { white-space: normal; min-height: 3rem; }
[data-testid="stCode"] { direction: ltr; text-align: left; }
.integrity-header {
    direction: DIRECTION; padding: 1.4rem 1.6rem; border-radius: 1rem;
    background: #102c32; color: #edf9f6; margin-bottom: 1.25rem;
    border-inline-start: .35rem solid #5ce0bb;
}
.integrity-header h1 { color: inherit; margin: 0; padding: 0; }
.integrity-header p { margin: .4rem 0 0; color: #d1eee6; }
</style>
<section class="integrity-header" lang="LANGUAGE">
    <h1>APP_TITLE</h1>
    <p>APP_DESCRIPTION</p>
</section>
"""
    .replace("ALIGN", t("left", "right"))
    .replace("DIRECTION", t("ltr", "rtl"))
    .replace("LANGUAGE", t("en", "ar"))
    .replace("APP_TITLE", t("File Integrity Checker", "فحص سلامة الملفات"))
    .replace("APP_DESCRIPTION", t(
        "Verify a download against the publisher’s hash or compare two files using SHA-256.",
        "تحقّق من ملف حمّلته ببصمة الناشر، أو قارن محتوى ملفين باستخدام SHA-256.",
    )),
    unsafe_allow_html=True,
)


def fingerprint(upload):
    return hashlib.sha256(upload.getbuffer()).hexdigest()


def show_details(upload):
    st.write(t("File name", "اسم الملف"), upload.name)
    st.write(t("Size", "الحجم"), f"{upload.size:,}", t("bytes", "بايت"))
    st.write(t("Filename extension", "امتداد الاسم"), Path(upload.name).suffix or t("None", "بدون امتداد"))


verify, compare, about = st.tabs([t("File hash", "بصمة الملف"), t("Compare files", "مقارنة ملفين"), t("About", "عن المشروع")])

with verify:
    st.subheader(t("Calculate the file hash", "حساب بصمة الملف"))
    st.write(t("Upload a file to see its SHA-256 hash immediately.", "ارفع الملف لتظهر بصمة SHA-256 مباشرة."))
    download = st.file_uploader(t("Downloaded file", "الملف الذي حمّلته"), key="download")

    if download is not None:
        actual = fingerprint(download)
        show_details(download)
        st.write(t("Computed SHA-256 hash", "بصمة SHA-256 المحسوبة"))
        st.code(actual, language=None)

        with st.expander(t("Compare with a publisher’s hash (optional)", "المقارنة مع بصمة الناشر (اختياري)")):
            expected = st.text_input(
                t("Published SHA-256 hash", "بصمة SHA-256 المنشورة"),
                max_chars=256,
            ).strip().lower()
            if expected:
                if re.fullmatch(r"[0-9a-f]{64}", expected) is None:
                    st.error(t("Enter 64 hexadecimal characters (0–9, A–F).", "أدخل 64 خانة من الأرقام والحروف من A إلى F."))
                elif actual == expected:
                    st.success(t("The file hash matches the reference hash.", "بصمة الملف تطابق البصمة المدخلة."))
                else:
                    st.warning(t("The file hash differs from the reference hash.", "بصمة الملف تختلف عن البصمة المدخلة."))

with compare:
    st.subheader(t("Compare the contents of two files", "مقارنة محتوى ملفين"))
    original = st.file_uploader(t("Original file", "الملف الأصلي"), key="original")
    comparison = st.file_uploader(t("File to compare", "نسخة المقارنة"), key="comparison")
    if original is not None and comparison is not None:
        original_hash = fingerprint(original)
        comparison_hash = fingerprint(comparison)
        if original_hash == comparison_hash:
            st.success(t("The file contents match.", "المحتوى متطابق."))
        else:
            st.warning(t("The file contents differ.", "المحتوى مختلف."))
        st.write(t("Original file hash", "بصمة الملف الأصلي"))
        st.code(original_hash, language=None)
        st.write(t("Comparison file hash", "بصمة نسخة المقارنة"))
        st.code(comparison_hash, language=None)

with about:
    st.subheader(t("About the graduation project", "عن مشروع التخرج"))
    st.write(t("A cybersecurity web tool for verifying the integrity of downloaded files.", "أداة ويب في الأمن السيبراني تساعد المستخدم على التحقق من سلامة الملفات بعد تنزيلها."))
    st.subheader(t("How it works", "كيف تعمل؟"))
    st.write(t("Python computes a SHA-256 hash from the file contents, then compares it with a reference hash or a second file hash.", "يحسب التطبيق بصمة SHA-256 من محتوى الملف ببايثون، ثم يقارنها بالبصمة المدخلة أو ببصمة الملف الثاني."))
    st.subheader(t("Verification limits", "حدود التحقق"))
    st.write(t("Verification depends on a trusted source for the reference hash. A match confirms integrity against that reference. Malware detection requires separate tools.", "تعتمد نتيجة التحقق من التنزيل على موثوقية مصدر البصمة. تطابقها يؤكد سلامة المحتوى مقارنة بالبصمة المرجعية. فحص البرمجيات الضارة له أدوات أخرى."))
    st.subheader(t("Demo exercise", "تجربة للعرض"))
    st.write(t("Compare a file with a copy. Edit one character in the copy and compare again to see the hash change.", "قارن ملفًا بنسخة منه. عدّل حرفًا في النسخة وأعد المقارنة لترى كيف تتغيّر البصمة."))
    st.caption(t("Built with Python, Streamlit, and hashlib. Files are sent to the app server for hashing.", "التقنيات: Python وStreamlit وhashlib. تُرسل الملفات إلى خادم التطبيق لحساب البصمة."))
    st.markdown(t("[Source code on GitHub](https://github.com/italalawadh/file-integrity-checker)", "[الكود المصدري على GitHub](https://github.com/italalawadh/file-integrity-checker)"))

    st.write(t("Developed by Talal Almutairi", "إعداد الطالب طلال المطيري"))
