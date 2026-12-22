import streamlit as st
import sqlite3

# إعدادات الصفحة والهوية البصرية لمشروع مُطابق
st.set_page_config(page_title="مُطابق | MOTABEQ", page_icon="🔍", layout="centered")

st.markdown("""
    <style>
    .stApp {
        background-color: #F7F4FC;
        direction: rtl;
        text-align: right;
    }
    h1, h2, h3, p, label, .stMarkdown {
        color: #393044 !important;
        text-align: right;
    }
    .title-text {
        color: #8B68B5 !important;
        text-align: center;
        font-size: 2.5rem;
        font-weight: bold;
    }
    .subtitle-text {
        color: #393044 !important;
        text-align: center;
        font-size: 1.2rem;
        margin-bottom: 20px;
    }
    .stButton>button {
        background-color: #8B68B5;
        color: #FFFFFF !important;
        font-weight: bold;
        border-radius: 8px;
        width: 100%;
    }
    </style>
""", unsafe_allow_html=True)

# قاعدة البيانات
DATABASE_NAME = "motabeq.db"

def connect_database():
    return sqlite3.connect(DATABASE_NAME, check_same_thread=False)

def create_table():
    conn = connect_database()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            color TEXT,
            location TEXT,
            description TEXT,
            report_type TEXT
        )
    """)
    conn.commit()
    conn.close()

def add_item(name, color, location, description, report_type):
    conn = connect_database()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO items (name, color, location, description, report_type) VALUES (?, ?, ?, ?, ?)",
        (name, color, location, description, report_type)
    )
    conn.commit()
    conn.close()

def get_all_items():
    conn = connect_database()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items")
    items = cursor.fetchall()
    conn.close()
    return items

def compare_items(lost, found):
    score = 0
    if lost[1].strip().lower() == found[1].strip().lower():
        score += 40
    if lost[2].strip().lower() == found[2].strip().lower():
        score += 25
    if lost[3].strip().lower() == found[3].strip().lower():
        score += 25
    if lost[4] and found[4]:
        if lost[4].strip().lower() in found[4].strip().lower() or found[4].strip().lower() in lost[4].strip().lower():
            score += 10
    return score

create_table()

# واجهة الموقع
st.markdown('<div class="title-text">مُطابق | MOTABEQ</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle-text">نظام ذكي للمفقودات والموجودات</div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["إضافة بلاغ مفقود", "إضافة بلاغ موجود", "البحث عن تطابق", "جميع البلاغات"])

with tab1:
    st.subheader("إضافة بلاغ عن غرض مفقود")
    with st.form("lost_form", clear_on_submit=True):
        name = st.text_input("اسم الغرض:")
        color = st.text_input("لون الغرض:")
        location = st.text_input("الموقع:")
        desc = st.text_input("وصف الغرض:")
        if st.form_submit_button("حفظ البلاغ"):
            if name and color and location:
                add_item(name, color, location, desc, "مفقود")
                st.success("تمت إضافة البلاغ بنجاح!")
            else:
                st.warning("يرجى تعبئة اسم الغرض واللون والموقع.")

with tab2:
    st.subheader("إضافة بلاغ عن غرض موجود")
    with st.form("found_form", clear_on_submit=True):
        name = st.text_input("اسم الغرض:")
        color = st.text_input("لون الغرض:")
        location = st.text_input("الموقع:")
        desc = st.text_input("وصف الغرض:")
        if st.form_submit_button("حفظ البلاغ"):
            if name and color and location:
                add_item(name, color, location, desc, "موجود")
                st.success("تمت إضافة البلاغ بنجاح!")
            else:
                st.warning("يرجى تعبئة اسم الغرض واللون والموقع.")

with tab3:
    st.subheader("نتائج التطابق الذكي")
    if st.button("ابدأ البحث عن تطابق"):
        items = get_all_items()
        lost_items = [i for i in items if i[5] == "مفقود"]
        found_items = [i for i in items if i[5] == "موجود"]
        results = []
        for l in lost_items:
            for f in found_items:
                s = compare_items(l, f)
                if s >= 30:
                    results.append((s, l, f))
        results.sort(key=lambda x: x[0], reverse=True)
        if not results:
            st.info("لا توجد مطابقات مناسبة حاليًا.")
        else:
            for s, l, f in results:
                st.success(f"**نسبة التطابق: {s}%** | المفقود: {l[1]} | الموجود: {f[1]} | اللون: {l[2]} | الموقع: {l[3]}")

with tab4:
    st.subheader("قائمة البلاغات المسجلة")
    items = get_all_items()
    if not items:
        st.info("لا توجد بلاغات محفوظة.")
    else:
        for item in items:
            st.info(f"**رقم البلاغ #{item[0]} ({item[5]})** — الغرض: {item[1]} | اللون: {item[2]} | الموقع: {item[3]} | الوصف: {item[4]}")