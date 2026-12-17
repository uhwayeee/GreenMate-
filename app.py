
import sqlite3
from datetime import date

import streamlit as st


# ---------- GreenMate 页面主题 ----------


st.markdown("""
<style>

/* 全局页面 */
.stApp {
    background: #F6F7F1;
    color: #35483D;
    font-family: "Microsoft YaHei", sans-serif;
}

/* 主内容区域 */
.block-container {
    padding-top: 2.5rem;
    padding-bottom: 3rem;
    max-width: 1180px;
}

/* 标题层次 */
h1 {
    color: #345642 !important;
    font-weight: 800 !important;
    letter-spacing: -1px;
}

h2 {
    color: #496B55 !important;
    font-weight: 750 !important;
    margin-top: 1.2rem !important;
}

h3 {
    color: #58775E !important;
    font-weight: 650 !important;
}

/* 正文 */
p, label, .stMarkdown {
    color: #46594B;
}

/* 侧边栏 */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #E8EFE5, #F0F3EA);
    border-right: 1px solid #DCE5D8;
}

/* 侧边栏选项 */
section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 8px 10px;
    border-radius: 9px;
}

/* 按钮 */
.stButton > button,
.stFormSubmitButton > button {
    background: #66866C;
    color: white !important;
    border: 1px solid #66866C;
    border-radius: 11px;
    padding: 0.6rem 1.2rem;
    font-weight: 650;
    transition: all 0.2s ease;
}

/* 按钮悬停 */
.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #496B55;
    border-color: #496B55;
    color: white !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 10px rgba(53, 86, 66, 0.15);
}

/* 输入框 */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"],
.stDateInput input {
    border-radius: 10px !important;
}

/* 统计卡片 */
div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E5EADF;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 3px 12px rgba(53, 72, 61, 0.05);
}

/* 统计数字 */
div[data-testid="stMetricValue"] {
    color: #496B55;
    font-weight: 750;
}

/* 普通卡片 */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 15px;
    border-color: #E3E9DF;
}

/* 展开区域 */
div[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E3E9DF;
    border-radius: 14px;
    overflow: hidden;
}

/* 提示框 */
div[data-testid="stAlert"] {
    border-radius: 12px;
}

/* 分隔线 */
hr {
    border-color: #DDE5D9;
    margin-top: 1.5rem;
    margin-bottom: 1.5rem;
}

/* 图片圆角 */
.stImage img {
    border-radius: 13px;
}

/* 页脚 */
footer {
    visibility: hidden;
}

/* 顶部工具栏 */
header[data-testid="stHeader"] {
    background: rgba(246, 247, 241, 0.8);
}

</style>
""", unsafe_allow_html=True)


# ---------- 页面主题结束 ----------


DB_NAME = "greenmate.db"


# ---------- 数据库 ----------

def get_connection():
    return sqlite3.connect(DB_NAME)



def init_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS plants (
            name TEXT PRIMARY KEY,
            type TEXT,
            light TEXT,
            water TEXT,
            temperature TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS care_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plant_name TEXT NOT NULL,
            task_type TEXT NOT NULL,
            due_date TEXT NOT NULL,
            note TEXT,
            status TEXT DEFAULT '待完成'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS growth_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plant_name TEXT NOT NULL,
            record_date TEXT NOT NULL,
            growth_status TEXT NOT NULL,
            note TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS plant_images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plant_name TEXT NOT NULL,
            image_path TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS growth_record_images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_id INTEGER NOT NULL,
            image_path TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()



def get_all_plants():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM plants ORDER BY name")
    plants = cursor.fetchall()
    conn.close()
    return plants


def delete_plant(plant_name):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM plants WHERE name = ?",
        (plant_name,)
    )

    conn.commit()
    conn.close()
    
def get_plant(name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM plants WHERE name = ?", (name,))
    plant = cursor.fetchone()
    conn.close()
    return plant


def get_all_tasks():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, plant_name, task_type, due_date, note, status
        FROM care_tasks
        ORDER BY due_date ASC, id DESC
    """)
    tasks = cursor.fetchall()
    conn.close()
    return tasks


def get_growth_records(plant_name=None):
    conn = get_connection()
    cursor = conn.cursor()

    if plant_name:
        cursor.execute("""
            SELECT id, plant_name, record_date, growth_status, note
            FROM growth_records
            WHERE plant_name = ?
            ORDER BY record_date DESC, id DESC
        """, (plant_name,))
    else:
        cursor.execute("""
            SELECT id, plant_name, record_date, growth_status, note
            FROM growth_records
            ORDER BY record_date DESC, id DESC
        """)

    records = cursor.fetchall()
    conn.close()
    return records


# 初始化数据库
init_database()



# ---------- GreenMate 页面美化 ----------

st.markdown("""
<style>

/* 页面背景 */
.stApp {
    background-color: #F7F8F3;
}

/* 页面主体宽度与留白 */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1150px;
}

/* 页面标题 */
h1, h2, h3 {
    color: #385844;
}

/* 普通文字 */
p, label {
    color: #4F5F52;
}

/* 左侧导航栏 */
[data-testid="stSidebar"] {
    background-color: #EEF2E9;
}

/* 统计数据卡片 */
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E4EADF;
    padding: 18px;
    border-radius: 14px;
}

/* 按钮 */
.stButton > button {
    background-color: #66866D;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 8px 18px;
    transition: background-color 0.2s ease;
}

/* 鼠标悬停 */
.stButton > button:hover {
    background-color: #496B55;
    color: white;
    border: none;
}

/* 内容卡片 */
[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 14px;
    border-color: #E2E9DE;
}

/* 分隔线 */
hr {
    border-color: #E1E8DD;
}

</style>
""", unsafe_allow_html=True)


# ---------- 页面标题和导航 ----------

st.title("🌿 GreenMate 绿色伙伴")
st.caption("记录植物成长，让日常养护更简单。")

menu_options = [
    "首页",
    "植物库",
    "添加植物",
    "植物档案",
    "编辑植物档案",
    "搜索植物",
    "养护计划",
    "生长记录",
    "AI养护顾问"
]

if "home_navigation" in st.session_state:
    if st.session_state["home_navigation"] in menu_options:
        default_index = menu_options.index(
            st.session_state["home_navigation"]
        )
    else:
        default_index = 0
else:
    default_index = 0


menu_icons = {
    "首页": "🏠 首页",
    "植物库": "🌿 植物库",
    "添加植物": "➕ 添加植物",
    "植物档案": "🌱 植物档案",
    "编辑植物档案": "✏️ 编辑植物档案",
    "搜索植物": "🔍 搜索植物",
    "养护计划": "📅 养护计划",
    "生长记录": "📖 生长记录",
    "AI养护顾问": "🤖 AI养护顾问"
}

menu = st.sidebar.radio(
    "功能导航",
    menu_options,
    index=default_index,
    format_func=lambda option: menu_icons[option]
)



# ---------- 首页 ----------



if menu == "首页":
    plants = get_all_plants()
    tasks = get_all_tasks()
    records = get_growth_records()

    today = date.today()

    pending_tasks = [
        task for task in tasks if task[5] == "待完成"
    ]

    completed_tasks = [
        task for task in tasks if task[5] == "已完成"
    ]

    overdue_tasks = [
        task for task in pending_tasks
        if date.fromisoformat(task[3]) < today
    ]

    today_tasks = [
        task for task in pending_tasks
        if date.fromisoformat(task[3]) == today
    ]

    upcoming_tasks = [
        task for task in pending_tasks
        if date.fromisoformat(task[3]) > today
    ]

    # 欢迎横幅
    st.markdown("""
    <div style="
        background: linear-gradient(120deg, #496B55, #78977A);
        padding: 35px 32px;
        border-radius: 18px;
        color: white;
        margin-bottom: 25px;
    ">
        <div style="font-size: 14px; opacity: 0.85;">
            YOUR PERSONAL PLANT ASSISTANT
        </div>
        <h1 style="color: white !important; margin: 12px 0;">
            Welcome to GreenMate 🌿
        </h1>
        <div style="font-size: 16px; color: white;">
            用心记录每一次生长，让植物养护变得简单。
        </div>
    </div>
    """, unsafe_allow_html=True)

    # 数据统计
    st.subheader("📊 我的植物空间")

    col1, col2, col3 = st.columns(3)

    col1.metric("🌱 植物总数", len(plants))
    col2.metric("📅 待完成任务", len(pending_tasks))
    col3.metric("📖 生长记录", len(records))

    st.markdown("<br>", unsafe_allow_html=True)

    # 功能入口
    st.subheader("🪴 功能中心")

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.markdown("### 🌿 植物档案")
            st.write("管理植物信息，查看光照、浇水和温度需求。")
            if st.button("查看植物档案", key="home_plants"):
                st.session_state["home_navigation"] = "植物档案"
                st.rerun()

        with st.container(border=True):
            st.markdown("### 📅 养护计划")
            st.write("安排浇水、施肥和日常养护任务。")
            if st.button("查看养护计划", key="home_tasks"):
                st.session_state["home_navigation"] = "养护计划"
                st.rerun()

    with col2:
        with st.container(border=True):
            st.markdown("### 📖 生长记录")
            st.write("记录植物的成长变化，保存每一次观察。")
            if st.button("查看生长记录", key="home_records"):
                st.session_state["home_navigation"] = "生长记录"
                st.rerun()

        with st.container(border=True):
            st.markdown("### 🤖 AI养护顾问")
            st.write("描述植物问题，获取初步养护建议。")
            if st.button("咨询养护顾问", key="home_ai"):
                st.session_state["home_navigation"] = "AI养护顾问"
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # 今日养护概览
    st.subheader("🌼 今日养护概览")

    col1, col2, col3 = st.columns(3)
    col1.metric("⚠️ 已逾期", len(overdue_tasks))
    col2.metric("📌 今日待办", len(today_tasks))
    col3.metric("🗓️ 即将到期", len(upcoming_tasks))

    if overdue_tasks:
        st.warning(f"目前有 {len(overdue_tasks)} 项养护任务已经逾期。")

        for task in overdue_tasks[:3]:
            st.write(f"⚠️ {task[1]}：{task[2]}（计划日期：{task[3]}）")

    if today_tasks:
        st.info("今天需要完成的养护任务：")

        for task in today_tasks[:5]:
            st.write(f"🌿 {task[1]}：{task[2]}")

    if not overdue_tasks and not today_tasks:
        st.success("今天没有逾期或待处理的养护任务！")

    if upcoming_tasks:
        with st.expander("查看即将到期的任务"):
            for task in upcoming_tasks[:5]:
                st.write(f"🌱 {task[1]}：{task[2]}（计划日期：{task[3]}）")

    st.caption(
        f"已完成 {len(completed_tasks)} 项养护任务，"
        f"累计保存 {len(records)} 条植物生长记录。"
    )

    st.divider()

    # 最近的生长记录
    st.subheader("📖 最近的植物成长记录")

    if records:
        for record in records[:3]:
            record_id, plant_name, record_date, growth_status, note = record

            with st.container(border=True):
                st.write(f"**🌿 {plant_name} · {record_date}**")
                st.write(growth_status)

                if note:
                    st.caption(f"备注：{note}")

                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT image_path
                    FROM growth_record_images
                    WHERE record_id = ?
                    ORDER BY id DESC
                """, (record_id,))

                images = cursor.fetchall()
                conn.close()

                for image in images:
                    import os
                    if os.path.exists(image[0]):
                        st.image(image[0], width=220)
    else:
        st.info("还没有植物成长记录，快去记录植物的变化吧！")

    

# ---------- 添加植物 ----------


elif menu == "添加植物":
    st.subheader("🌱 添加植物")
    st.caption("为你的绿色伙伴建立专属档案，记录它的基本信息和养护需求。")

    st.markdown("""
    <div style="
        background-color: #EEF3EA;
        padding: 16px 20px;
        border-radius: 12px;
        margin-bottom: 20px;
        color: #496B55;
    ">
        <strong>🌿 小提示</strong><br>
        填写植物名称和养护信息，让 GreenMate 帮你更好地管理植物。
    </div>
    """, unsafe_allow_html=True)

    with st.form("add_plant_form"):
        st.markdown("### 🪴 基本信息")

        name = st.text_input(
            "植物名称",
            placeholder="例如：发财树"
        )

        plant_type = st.text_input(
            "植物类型",
            placeholder="例如：观叶植物"
        )

        st.divider()

        st.markdown("### 🌤️ 养护信息")

        col1, col2 = st.columns(2)

        with col1:
            light = st.text_input(
                "光照需求",
                placeholder="例如：明亮的散射光"
            )

            temperature = st.text_input(
                "适宜温度",
                placeholder="例如：18～30℃"
            )

        with col2:
            water = st.text_area(
                "浇水要求",
                placeholder="例如：土壤表层干燥后浇透",
                height=100
            )

        st.divider()

        submitted = st.form_submit_button(
            "🌱 保存植物档案",
            use_container_width=True
        )

        if submitted:
            if not name.strip():
                st.error("请先填写植物名称。")

            elif get_plant(name.strip()):
                st.warning("这株植物已经有档案了，请前往编辑植物档案。")

            else:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    INSERT INTO plants
                    (name, type, light, water, temperature)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    name.strip(),
                    plant_type,
                    light,
                    water,
                    temperature
                ))

                conn.commit()
                conn.close()

                st.success(f"🎉 {name.strip()} 的植物档案添加成功！")
                st.balloons()


#--------------植物库--------------



elif menu == "植物库":
    st.subheader("🌿 GreenMate 默认植物库")
    st.write("发现身边的绿色伙伴，了解它们的生长习性。")
    st.caption("精选五种常见植物，查看养护信息并加入个人植物档案。")

    default_plants = [
        (
            "绿萝",
            "观叶植物",
            "明亮的散射光，避免强烈直射阳光",
            "土壤表层干燥后浇透，避免积水",
            "18～30℃"
        ),
        (
            "龟背竹",
            "观叶植物",
            "明亮的散射光，避免夏季强光直射",
            "土壤表层稍干后浇水，保持适度湿润",
            "20～30℃"
        ),
        (
            "吊兰",
            "观叶植物",
            "明亮的散射光，也能适应较弱光照",
            "土壤表层干燥后浇透",
            "15～25℃"
        ),
        (
            "虎尾兰",
            "多肉型观叶植物",
            "明亮光照，也能耐受较弱光照",
            "土壤完全干燥后再浇水，避免积水",
            "20～30℃"
        ),
        (
            "玉树",
            "多肉植物",
            "充足光照，适合阳光较好的位置",
            "土壤干透后浇透，避免频繁浇水",
            "15～25℃"
        )
    ]

    plant_icons = {
        "绿萝": "🌿",
        "龟背竹": "🍃",
        "吊兰": "🌱",
        "虎尾兰": "🌵",
        "玉树": "🪴"
    }

    st.markdown("""
    <style>
    .plant-card-title {
        color: #496B55;
        font-size: 21px;
        font-weight: 650;
        margin-bottom: 4px;
    }
    .plant-card-type {
        color: #849582;
        font-size: 13px;
        margin-bottom: 14px;
    }
    .plant-info-label {
        color: #82917F;
        font-size: 12px;
        margin-bottom: 3px;
    }
    .plant-info-value {
        color: #465849;
        font-size: 14px;
        line-height: 1.6;
        margin-bottom: 12px;
    }
    </style>
    """, unsafe_allow_html=True)

    columns = st.columns(2)

    for index, plant in enumerate(default_plants):
        with columns[index % 2]:
            with st.container(border=True):
                st.markdown(
                    f"<div class='plant-card-title'>"
                    f"{plant_icons[plant[0]]} {plant[0]}</div>",
                    unsafe_allow_html=True
                )

                st.markdown(
                    f"<div class='plant-card-type'>{plant[1]}</div>",
                    unsafe_allow_html=True
                )

                st.markdown(
                    f"<div class='plant-info-label'>☀️ 光照需求</div>"
                    f"<div class='plant-info-value'>{plant[2]}</div>"
                    f"<div class='plant-info-label'>💧 浇水要求</div>"
                    f"<div class='plant-info-value'>{plant[3]}</div>"
                    f"<div class='plant-info-label'>🌡️ 适宜温度</div>"
                    f"<div class='plant-info-value'>{plant[4]}</div>",
                    unsafe_allow_html=True
                )

                if get_plant(plant[0]) is not None:
                    st.success("这株植物已经在你的植物档案中啦！")
                else:
                    if st.button(
                        "➕ 加入我的植物档案",
                        key=f"add_default_{plant[0]}",
                        use_container_width=True
                    ):
                        conn = get_connection()
                        cursor = conn.cursor()

                        cursor.execute(
                            """
                            INSERT INTO plants
                            (name, type, light, water, temperature)
                            VALUES (?, ?, ?, ?, ?)
                            """,
                            plant
                        )

                        conn.commit()
                        conn.close()

                        st.success(
                            f"已成功将{plant[0]}加入我的植物档案！"
                        )
                        st.rerun()

    st.divider()
    st.caption("GreenMate · 让每一株植物都有自己的成长故事 🌱")


# ---------- 查看植物档案 ----------



elif menu == "植物档案":
    st.subheader("🌱 我的植物档案")
    st.caption("这里保存着属于你的每一株植物，以及它们的成长照片。")

    plants = get_all_plants()

    if not plants:
        st.info("目前还没有植物档案，请先添加植物。")

    else:
        st.markdown(f"**目前共有 {len(plants)} 株植物**")

        for plant in plants:
            with st.container(border=True):
                st.markdown(f"### 🌿 {plant[0]}")
                st.caption(plant[1] or "暂未填写植物类型")

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("☀️ **光照需求**")
                    st.write(plant[2] or "暂未填写")

                    st.markdown("💧 **浇水要求**")
                    st.write(plant[3] or "暂未填写")

                with col2:
                    st.markdown("🌡️ **适宜温度**")
                    st.write(plant[4] or "暂未填写")

                st.divider()

                st.markdown("#### 📷 植物照片")

                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute(
                    """
                    SELECT image_path
                    FROM plant_images
                    WHERE plant_name = ?
                    ORDER BY id DESC
                    LIMIT 1
                    """,
                    (plant[0],)
                )

                image_result = cursor.fetchone()
                conn.close()

                if image_result:
                    import os

                    if os.path.exists(image_result[0]):
                        st.image(
                            image_result[0],
                            caption=f"{plant[0]}的照片",
                            width=300
                        )
                    else:
                        st.warning("暂时找不到这张照片的文件。")
                else:
                    st.info("这株植物还没有上传照片。")

                uploaded_image = st.file_uploader(
                    f"为{plant[0]}上传照片",
                    type=["jpg", "jpeg", "png"],
                    key=f"upload_{plant[0]}"
                )

                if uploaded_image is not None:
                    if st.button(
                        "保存照片",
                        key=f"save_{plant[0]}",
                        use_container_width=True
                    ):
                        import os

                        os.makedirs("plant_images", exist_ok=True)

                        file_extension = os.path.splitext(
                            uploaded_image.name
                        )[1].lower()

                        image_path = os.path.join(
                            "plant_images",
                            f"{plant[0]}_photo{file_extension}"
                        )

                        with open(image_path, "wb") as file:
                            file.write(uploaded_image.getbuffer())

                        conn = get_connection()
                        cursor = conn.cursor()

                        cursor.execute(
                            """
                            INSERT INTO plant_images
                            (plant_name, image_path)
                            VALUES (?, ?)
                            """,
                            (plant[0], image_path)
                        )

                        conn.commit()
                        conn.close()

                        st.success("照片保存成功！")
                        st.rerun()



# ---------- 编辑植物档案 ----------


elif menu == "编辑植物档案":
    st.subheader("✏️ 编辑植物档案")
    st.caption("随时更新植物的生长习性，让每一份植物档案保持准确。")

    plants = get_all_plants()

    if not plants:
        st.info("目前还没有植物档案，可以先前往「添加植物」页面创建档案。")
    else:
        plant_names = [plant[0] for plant in plants]

        with st.container(border=True):
            st.markdown("### 🌿 选择植物")
            st.write("选择你想要修改的植物档案。")

            selected_name = st.selectbox(
                "植物名称",
                plant_names,
                key="edit_plant_select"
            )

        plant = get_plant(selected_name)

        with st.container(border=True):
            st.markdown("### 🪴 植物基本信息")
            st.write("根据植物的实际情况，修改以下档案内容。")

            with st.form("edit_plant_form"):
                col1, col2 = st.columns(2)

                with col1:
                    plant_type = st.text_input(
                        "植物类型",
                        value=plant[1] or "",
                        placeholder="例如：观叶植物"
                    )

                    light = st.text_area(
                        "光照需求",
                        value=plant[2] or "",
                        placeholder="例如：明亮的散射光",
                        height=110
                    )

                with col2:
                    temperature = st.text_input(
                        "适宜温度",
                        value=plant[4] or "",
                        placeholder="例如：18～30℃"
                    )

                    water = st.text_area(
                        "浇水要求",
                        value=plant[3] or "",
                        placeholder="例如：土壤表层干燥后浇透",
                        height=110
                    )

                st.divider()

                submitted = st.form_submit_button(
                    "🌱 保存修改",
                    use_container_width=True
                )

                if submitted:
                    conn = get_connection()
                    cursor = conn.cursor()

                    cursor.execute("""
                        UPDATE plants
                        SET type = ?, light = ?, water = ?, temperature = ?
                        WHERE name = ?
                    """, (
                        plant_type,
                        light,
                        water,
                        temperature,
                        selected_name
                    ))

                    conn.commit()
                    conn.close()

                    st.success(f"🌿「{selected_name}」的植物档案修改成功！")

        with st.container(border=True):
            st.markdown("### 🗑️ 删除植物档案")
            st.warning("删除后，该植物档案将从共享植物库中移除。")

            confirm_delete = st.checkbox(
                f"我确认删除「{selected_name}」",
                key="confirm_delete_plant"
            )

            if st.button(
                "🗑️ 删除当前植物档案",
                use_container_width=True,
                type="secondary"
            ):
                if confirm_delete:
                    delete_plant(selected_name)
                    st.success(f"已删除「{selected_name}」！")
                    st.rerun()
                else:
                    st.error("请先勾选确认框。")
                    

# ---------- 搜索植物 ----------


elif menu == "搜索植物":
    st.subheader("🔍 搜索植物")
    st.caption("输入植物名称，快速查找并查看对应的植物档案。")

    with st.container(border=True):
        st.markdown("### 🌿 查找你的绿色伙伴")
        keyword = st.text_input(
            "植物名称关键词",
            placeholder="例如：绿萝、发财树、吊兰……"
        )

    if keyword.strip():
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM plants
            WHERE name LIKE ?
            ORDER BY name
        """, ("%" + keyword.strip() + "%",))

        results = cursor.fetchall()
        conn.close()

        if results:
            st.success(f"找到 {len(results)} 株相关植物")

            for plant in results:
                with st.container(border=True):
                    st.markdown(f"### 🌱 {plant[0]}")

                    col1, col2 = st.columns(2)

                    with col1:
                        st.markdown("**🌿 植物类型**")
                        st.write(plant[1] or "暂未填写")

                        st.markdown("**☀️ 光照需求**")
                        st.write(plant[2] or "暂未填写")

                    with col2:
                        st.markdown("**💧 浇水要求**")
                        st.write(plant[3] or "暂未填写")

                        st.markdown("**🌡️ 适宜温度**")
                        st.write(plant[4] or "暂未填写")

        else:
            st.warning("没有找到相关植物，可以尝试更换关键词。")

    else:
        st.info("输入植物名称关键词，即可开始搜索。")



# ---------- 养护计划 ----------



elif menu == "养护计划":
    st.subheader("📅 植物养护计划")
    st.caption("合理安排浇水、施肥和日常护理，记录每一株植物的养护进度。")

    plants = get_all_plants()
    today = date.today()

    if not plants:
        st.info("请先添加植物，再创建养护计划。")
    else:
        plant_names = [plant[0] for plant in plants]

        # 添加养护任务
        with st.container(border=True):
            st.markdown("### ➕ 添加养护任务")
            st.write("为你的绿色伙伴安排下一次养护。")

            with st.form("add_task_form"):
                selected_plant = st.selectbox(
                    "选择植物",
                    plant_names
                )

                col1, col2 = st.columns(2)

                with col1:
                    task_type = st.selectbox(
                        "养护事项",
                        ["浇水", "施肥", "修剪", "换盆", "清洁叶片", "其他"]
                    )

                with col2:
                    due_date = st.date_input(
                        "计划日期",
                        value=today
                    )

                note = st.text_area(
                    "备注（选填）",
                    placeholder="例如：检查土壤湿度，适量浇水……",
                    height=90
                )

                submitted = st.form_submit_button(
                    "🌱 添加养护任务",
                    use_container_width=True
                )

                if submitted:
                    conn = get_connection()
                    cursor = conn.cursor()

                    cursor.execute("""
                        INSERT INTO care_tasks
                        (plant_name, task_type, due_date, note, status)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        selected_plant,
                        task_type,
                        due_date.isoformat(),
                        note,
                        "待完成"
                    ))

                    conn.commit()
                    conn.close()

                    st.success("养护任务添加成功！")
                    st.rerun()

        st.markdown("### 📋 养护任务清单")

        tasks = get_all_tasks()

        if not tasks:
            st.info("还没有养护任务，添加一条试试吧。")
        else:
            overdue_tasks = [
                task for task in tasks
                if task[5] == "待完成"
                and date.fromisoformat(task[3]) < today
            ]

            today_tasks = [
                task for task in tasks
                if task[5] == "待完成"
                and date.fromisoformat(task[3]) == today
            ]

            upcoming_tasks = [
                task for task in tasks
                if task[5] == "待完成"
                and date.fromisoformat(task[3]) > today
            ]

            completed_tasks = [
                task for task in tasks
                if task[5] == "已完成"
            ]

            pending_count = (
                len(overdue_tasks)
                + len(today_tasks)
                + len(upcoming_tasks)
            )

            # 任务统计
            with st.container(border=True):
                st.markdown("#### 📊 养护进度概览")

                col1, col2 = st.columns(2)
                col1.metric("待完成任务", pending_count)
                col2.metric("已完成任务", len(completed_tasks))

                col1, col2, col3 = st.columns(3)
                col1.metric("已逾期", len(overdue_tasks))
                col2.metric("今日待办", len(today_tasks))
                col3.metric("即将到期", len(upcoming_tasks))

            if overdue_tasks:
                st.warning(
                    f"目前有 {len(overdue_tasks)} 项养护任务已经逾期，记得及时处理。"
                )

            st.markdown("#### 🔎 查看任务")

            filter_status = st.selectbox(
                "任务筛选",
                ["全部任务", "待完成", "已完成", "已逾期", "今日待办", "即将到期"]
            )

            displayed_count = 0

            for task in tasks:
                task_id, plant_name, task_type, due_date, note, status = task

                task_date = date.fromisoformat(due_date)

                if filter_status == "待完成" and status != "待完成":
                    continue
                elif filter_status == "已完成" and status != "已完成":
                    continue
                elif filter_status == "已逾期" and not (
                    status == "待完成" and task_date < today
                ):
                    continue
                elif filter_status == "今日待办" and not (
                    status == "待完成" and task_date == today
                ):
                    continue
                elif filter_status == "即将到期" and not (
                    status == "待完成" and task_date > today
                ):
                    continue

                displayed_count += 1

                with st.container(border=True):
                    col1, col2 = st.columns([4, 1])

                    with col1:
                        st.markdown(f"#### 🌿 {plant_name}")
                        st.write(f"**养护事项：** {task_type}")
                        st.write(f"**计划日期：** {due_date}")

                        if status == "已完成":
                            st.success("✓ 已完成")
                        elif task_date < today:
                            st.error("已逾期，请及时处理")
                        elif task_date == today:
                            st.warning("今日待办")
                        else:
                            st.info("即将到期")

                        if note:
                            st.caption(f"📝 备注：{note}")

                    with col2:
                        if status == "待完成":
                            if st.button(
                                "标记完成",
                                key=f"complete_{task_id}",
                                use_container_width=True
                            ):
                                conn = get_connection()
                                cursor = conn.cursor()

                                cursor.execute("""
                                    UPDATE care_tasks
                                    SET status = '已完成'
                                    WHERE id = ?
                                """, (task_id,))

                                conn.commit()
                                conn.close()

                                st.rerun()

            if displayed_count == 0:
                st.info("当前筛选条件下没有养护任务。")


# ---------- 生长记录 ----------


elif menu == "生长记录":
    import os
    import uuid

    st.subheader("📖 植物生长记录")
    st.caption("记录每一次新叶生长、枝条变化和日常养护，让植物的成长有迹可循。")

    plants = get_all_plants()

    if not plants:
        st.info("请先添加植物，再创建生长记录。")
    else:
        plant_names = [plant[0] for plant in plants]

        # 添加生长记录
        with st.container(border=True):
            st.markdown("### ➕ 添加生长记录")
            st.write("记录植物今天的状态，也可以上传照片留住成长变化。")

            with st.form("add_growth_form"):
                selected_plant = st.selectbox(
                    "选择植物",
                    plant_names
                )

                record_date = st.date_input(
                    "观察日期",
                    value=date.today()
                )

                growth_status = st.text_area(
                    "生长情况",
                    placeholder="例如：长出了两片新叶，叶片颜色正常……",
                    height=110
                )

                note = st.text_area(
                    "补充备注（选填）",
                    placeholder="记录其他值得注意的变化……",
                    height=80
                )

                growth_image = st.file_uploader(
                    "上传成长照片（选填）",
                    type=["jpg", "jpeg", "png"]
                )

                submitted = st.form_submit_button(
                    "🌱 保存生长记录",
                    use_container_width=True
                )

                if submitted:
                    if not growth_status.strip():
                        st.error("请填写植物的生长情况。")
                    else:
                        conn = get_connection()
                        cursor = conn.cursor()

                        cursor.execute("""
                            INSERT INTO growth_records
                            (plant_name, record_date, growth_status, note)
                            VALUES (?, ?, ?, ?)
                        """, (
                            selected_plant,
                            record_date.isoformat(),
                            growth_status.strip(),
                            note
                        ))

                        record_id = cursor.lastrowid

                        if growth_image is not None:
                            os.makedirs("plant_images", exist_ok=True)

                            file_extension = os.path.splitext(
                                growth_image.name
                            )[1].lower()

                            image_name = (
                                f"growth_{record_id}_{uuid.uuid4().hex}"
                                f"{file_extension}"
                            )

                            image_path = os.path.join(
                                "plant_images",
                                image_name
                            )

                            with open(image_path, "wb") as file:
                                file.write(growth_image.getbuffer())

                            cursor.execute("""
                                INSERT INTO growth_record_images
                                (record_id, image_path)
                                VALUES (?, ?)
                            """, (
                                record_id,
                                image_path
                            ))

                        conn.commit()
                        conn.close()

                        st.success("生长记录保存成功！")
                        st.rerun()

        # 历史生长记录
        st.markdown("### 📚 历史生长记录")

        with st.container(border=True):
            selected_filter = st.selectbox(
                "选择要查看的植物",
                ["全部植物"] + plant_names
            )

        if selected_filter == "全部植物":
            records = get_growth_records()
        else:
            records = get_growth_records(selected_filter)

        st.metric("记录总数", len(records))

        if not records:
            st.info("还没有生长记录，可以先添加一条。")
        else:
            for record in records:
                record_id, plant_name, record_date, growth_status, note = record

                with st.container(border=True):
                    with st.expander(
                        f"🌿 {plant_name}  ·  {record_date}",
                        expanded=False
                    ):
                        st.markdown("#### 🌱 生长情况")
                        st.write(growth_status)

                        if note:
                            st.markdown("#### 📝 补充备注")
                            st.write(note)

                        conn = get_connection()
                        cursor = conn.cursor()

                        cursor.execute("""
                            SELECT image_path
                            FROM growth_record_images
                            WHERE record_id = ?
                            ORDER BY id DESC
                        """, (record_id,))

                        images = cursor.fetchall()
                        conn.close()

                        if images:
                            st.markdown("#### 📷 成长照片")

                            for image in images:
                                if os.path.exists(image[0]):
                                    st.image(image[0], width=300)
                        else:
                            st.caption("这条记录暂时没有照片。")



# ---------- AI养护顾问 ----------




elif menu == "AI养护顾问":
    st.subheader("🤖 GreenMate AI 养护顾问")
    st.caption("遇到植物养护问题时，来这里寻找一些实用的养护建议。")

    # 五种默认植物
    default_plants = [
        ("绿萝", "观叶植物", "明亮的散射光，避免强烈直射阳光", "土壤表层干燥后浇透，避免积水", "18～30℃"),
        ("龟背竹", "观叶植物", "明亮的散射光，避免夏季强光直射", "土壤表层稍干后浇水，保持适度湿润", "20～30℃"),
        ("吊兰", "观叶植物", "明亮的散射光，也能适应较弱光照", "土壤表层干燥后浇透", "15～25℃"),
        ("虎尾兰", "多肉型观叶植物", "明亮光照，也能耐受较弱光照", "土壤完全干燥后再浇水，避免积水", "20～30℃"),
        ("玉树", "多肉植物", "充足光照，适合阳光较好的位置", "土壤干透后浇透，避免频繁浇水", "15～25℃")
    ]

    # 合并默认植物和个人植物
    plant_data = {p[0]: p for p in default_plants}

    saved_plants = get_all_plants()

    for p in saved_plants:
        plant_data[p[0]] = p

    plant_names = list(plant_data.keys())

    # 选择植物
    with st.container(border=True):
        st.markdown("### 🌱 选择咨询植物")
        st.write("选择你想了解的植物，GreenMate 会参考它的养护档案。")

        selected_plant = st.selectbox(
            "你想咨询哪一种植物？",
            plant_names
        )

        plant = plant_data[selected_plant]

    # 植物档案
    with st.container(border=True):
        st.markdown("### 🌿 植物养护档案")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**植物名称**")
            st.write(plant[0])

            st.markdown("**植物类型**")
            st.write(plant[1] or "暂未填写")

            st.markdown("**光照需求**")
            st.write(plant[2] or "暂未填写")

        with col2:
            st.markdown("**浇水要求**")
            st.write(plant[3] or "暂未填写")

            st.markdown("**适宜温度**")
            st.write(plant[4] or "暂未填写")

    # 问题输入
    with st.container(border=True):
        st.markdown("### 💬 描述植物遇到的问题")

        problem = st.text_area(
            "请输入你的问题",
            placeholder="例如：我的龟背竹叶片发黄了，应该怎么办？",
            key="plant_advisor_problem",
            height=120
        )

        generate = st.button(
            "🤖 生成养护建议",
            key="generate_plant_advice",
            use_container_width=True
        )

    if generate:

        if not problem.strip():
            st.warning("请先描述植物遇到的问题。")

        else:
            text = problem.strip()
            advice = []

            advice.append(
                f"你选择的是{selected_plant}，属于{plant[1] or '植物'}。"
            )

            # 不同植物的基础养护特点
            if selected_plant == "绿萝":
                advice.append("绿萝适合明亮的散射光，避免长时间强烈阳光直射。")
                advice.append("浇水前检查土壤，表层干燥后再浇透，注意避免积水。")

            elif selected_plant == "龟背竹":
                advice.append("龟背竹适合明亮的散射光，夏季应避免强光直射。")
                advice.append("保持土壤适度湿润，避免长期积水。")

            elif selected_plant == "吊兰":
                advice.append("吊兰适合明亮的散射光，也能适应一定程度的弱光。")
                advice.append("土壤表层干燥后可以浇透，注意观察叶片状态。")

            elif selected_plant == "虎尾兰":
                advice.append("虎尾兰比较耐旱，适合明亮环境，也能耐受较弱光照。")
                advice.append("浇水前确认土壤已经干燥，避免频繁浇水。")

            elif selected_plant == "玉树":
                advice.append("玉树属于多肉植物，适合光照充足的环境。")
                advice.append("土壤干透后再浇透，避免盆土长期潮湿。")

            # 问题关键词识别
            matched = False

            if any(word in text for word in ["发黄", "黄叶", "变黄"]):
                matched = True
                advice.append("【黄叶分析】叶片发黄可能与浇水不当、光照不适、养分不足或自然老化有关。")
                advice.append("建议观察是老叶还是新叶发黄，并检查土壤湿度和近期光照变化。")

            if any(word in text for word in ["干枯", "枯萎", "干了", "萎蔫"]):
                matched = True
                advice.append("【干枯分析】叶片干枯或萎蔫可能与缺水、根系状态或环境变化有关。")
                advice.append("检查盆土干湿程度和根系状态，不要在没有确认原因前连续大量浇水。")

            if any(word in text for word in ["虫", "虫害", "虫子", "蚜虫", "红蜘蛛"]):
                matched = True
                advice.append("【虫害分析】检查叶片正反面、叶柄和嫩芽，观察是否有虫体、虫网或异常斑点。")
                advice.append("发现明显虫害时，可以先将植物与其他植物适当分开，再进一步判断虫害类型。")

            if any(word in text for word in ["徒长", "长得高", "细长", "细弱"]):
                matched = True
                advice.append("【徒长分析】植株徒长可能与光照不足有关，也可能受到品种和生长阶段影响。")
                advice.append("可以根据植物习性逐步调整光照，避免突然放到强烈阳光下。")

            if any(word in text for word in ["不长", "生长慢", "没变化", "不生长"]):
                matched = True
                advice.append("【生长缓慢分析】生长速度可能受到季节、光照、温度、根系状态和养分影响。")
                advice.append("建议先检查生长环境，持续观察一段时间，不要频繁改变养护方式。")

            if any(word in text for word in ["浇水", "缺水", "水多", "积水"]):
                matched = True
                advice.append("【浇水建议】不要只按照固定日期浇水，应结合土壤湿度、花盆大小和环境温度判断。")
                advice.append(f"这株植物的档案浇水要求是：{plant[3] or '暂未填写'}。")

            if any(word in text for word in ["光照", "阳光", "太阳", "晒"]):
                matched = True
                advice.append("【光照建议】调整光照环境时尽量循序渐进，避免突然暴晒。")
                advice.append(f"这株植物的档案光照需求是：{plant[2] or '暂未填写'}。")

            if any(word in text for word in ["温度", "太冷", "太热", "受冻"]):
                matched = True
                advice.append("【温度建议】注意避免温度突然变化，尽量远离空调出风口和冷热风。")
                advice.append(f"这株植物的适宜温度为：{plant[4] or '暂未填写'}。")

            if any(word in text for word in ["施肥", "肥料", "营养"]):
                matched = True
                advice.append("【施肥建议】施肥需要结合植物生长状态和季节，不要在植物状态异常时盲目增加肥料。")
                advice.append("使用肥料时应遵循产品说明，避免浓度过高或施肥过量。")

            if any(word in text for word in ["换盆", "盆土", "土壤", "根系"]):
                matched = True
                advice.append("【土壤与根系建议】可以观察盆土是否板结、排水是否顺畅，以及根系是否有异常。")
                advice.append("是否需要换盆，应结合根系生长空间和盆土状况判断。")

            if not matched:
                advice.append("目前没有匹配到明确的问题类型。")
                advice.append("可以补充描述叶片、茎部、土壤的变化，以及近期浇水和光照情况。")

            # 展示养护建议
            with st.container(border=True):
                st.markdown("### 💡 GreenMate 养护建议")

                for index, item in enumerate(advice, start=1):
                    st.markdown(f"**{index}.** {item}")

                st.info(
                    f"本次建议参考了「{selected_plant}」的植物资料。"
                )

                st.caption(
                    "说明：当前为本地规则匹配版智能顾问，"
                    "尚未连接在线大语言模型。建议仅供日常观察参考。"
                )


st.divider()
st.caption("GreenMate · 让每一株植物都得到细心照料 🌱")
