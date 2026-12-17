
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


# ---------- 页面标题和导航 ----------

st.title("🌿 GreenMate 绿色伙伴")
st.caption("记录植物成长，让日常养护更简单。")

if "home_navigation" in st.session_state:
    default_index = [
        "首页",
        "添加植物",
        "植物档案",
        "编辑植物档案",
        "搜索植物",
        "养护计划",
        "生长记录",
        "AI养护顾问"
    ].index(st.session_state["home_navigation"])
else:
    default_index = 0

menu = st.sidebar.radio(
    "功能导航",
    [
        "首页",
        "植物库",
        "添加植物",
        "植物档案",
        "编辑植物档案",
        "搜索植物",
        "养护计划",
        "生长记录",
        "AI养护顾问"
    ],
    index=default_index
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

    with st.form("add_plant_form"):
        name = st.text_input("植物名称")
        plant_type = st.text_input("植物类型")
        light = st.text_input("光照需求")
        water = st.text_input("浇水要求")
        temperature = st.text_input("适宜温度")

        submitted = st.form_submit_button("保存植物档案")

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

                st.success("植物档案添加成功！")


#--------------植物库--------------

elif menu == "植物库":
    st.subheader("🌿 GreenMate 默认植物库")
    st.write("这里收录了五种常见植物及其基础养护信息。")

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

    for plant in default_plants:
        with st.expander(f"🪴 {plant[0]}"):
            st.write(f"**植物类型：** {plant[1]}")
            st.write(f"**光照需求：** {plant[2]}")
            st.write(f"**浇水要求：** {plant[3]}")
            st.write(f"**适宜温度：** {plant[4]}")
            st.divider()

            
# ---------- 查看植物档案 ----------


elif menu == "植物档案":
    st.subheader("🪴 我的植物档案")

    plants = get_all_plants()

    if not plants:
        st.info("目前还没有植物档案，请先添加植物。")
    else:
        for plant in plants:
            with st.expander(f"🌿 {plant[0]}"):

                st.write(f"**植物类型：** {plant[1] or '暂未填写'}")
                st.write(f"**光照需求：** {plant[2] or '暂未填写'}")
                st.write(f"**浇水要求：** {plant[3] or '暂未填写'}")
                st.write(f"**适宜温度：** {plant[4] or '暂未填写'}")

                st.divider()

                st.write("📷 **植物照片**")

                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute(
                    "SELECT image_path FROM plant_images WHERE plant_name = ? ORDER BY id DESC LIMIT 1",
                    (plant[0],)
                )

                image_result = cursor.fetchone()
                conn.close()

                if image_result:
                    st.image(image_result[0], caption=f"{plant[0]}的照片", width=300)
                else:
                    st.info("这株植物还没有上传照片。")

                uploaded_image = st.file_uploader(
                    f"为{plant[0]}上传照片",
                    type=["jpg", "jpeg", "png"],
                    key=f"upload_{plant[0]}"
                )

                if uploaded_image is not None:
                    if st.button("保存照片", key=f"save_{plant[0]}"):

                        import os

                        os.makedirs("plant_images", exist_ok=True)

                        file_extension = os.path.splitext(uploaded_image.name)[1].lower()
                        image_path = os.path.join(
                            "plant_images",
                            f"{plant[0]}_{uploaded_image.file_id if hasattr(uploaded_image, 'file_id') else 'photo'}{file_extension}"
                        )

                        with open(image_path, "wb") as file:
                            file.write(uploaded_image.getbuffer())

                        conn = get_connection()
                        cursor = conn.cursor()

                        cursor.execute(
                            "INSERT INTO plant_images (plant_name, image_path) VALUES (?, ?)",
                            (plant[0], image_path)
                        )

                        conn.commit()
                        conn.close()

                        st.success("照片保存成功！")
                        st.rerun()



# ---------- 编辑植物档案 ----------

elif menu == "编辑植物档案":
    st.subheader("✏️ 编辑植物档案")

    plants = get_all_plants()

    if not plants:
        st.info("目前没有植物可以编辑。")
    else:
        plant_names = [plant[0] for plant in plants]
        selected_name = st.selectbox("选择要编辑的植物", plant_names)

        plant = get_plant(selected_name)

        with st.form("edit_plant_form"):
            plant_type = st.text_input(
                "植物类型",
                value=plant[1] or ""
            )
            light = st.text_input(
                "光照需求",
                value=plant[2] or ""
            )
            water = st.text_input(
                "浇水要求",
                value=plant[3] or ""
            )
            temperature = st.text_input(
                "适宜温度",
                value=plant[4] or ""
            )

            submitted = st.form_submit_button("保存修改")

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

                st.success("植物档案修改成功！")


# ---------- 搜索植物 ----------

elif menu == "搜索植物":
    st.subheader("🔍 搜索植物")

    keyword = st.text_input("输入植物名称关键词")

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
            for plant in results:
                st.write(f"### 🌿 {plant[0]}")
                st.write(f"植物类型：{plant[1] or '暂未填写'}")
                st.write(f"光照需求：{plant[2] or '暂未填写'}")
                st.write(f"浇水要求：{plant[3] or '暂未填写'}")
                st.write(f"适宜温度：{plant[4] or '暂未填写'}")
                st.divider()
        else:
            st.warning("没有找到相关植物。")


# ---------- 养护计划 ----------


elif menu == "养护计划":
    st.subheader("📅 植物养护计划")
    st.write("为植物安排浇水、施肥等任务，记录每天的养护进度。")

    plants = get_all_plants()
    today = date.today()

    if not plants:
        st.info("请先添加植物，再创建养护计划。")
    else:
        plant_names = [plant[0] for plant in plants]

        st.markdown("### ➕ 添加养护任务")

        with st.form("add_task_form"):
            selected_plant = st.selectbox(
                "选择植物",
                plant_names
            )

            task_type = st.selectbox(
                "养护事项",
                ["浇水", "施肥", "修剪", "换盆", "清洁叶片", "其他"]
            )

            due_date = st.date_input(
                "计划日期",
                value=today
            )

            note = st.text_area("备注（选填）")

            submitted = st.form_submit_button("添加养护任务")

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

        st.divider()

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

            col1, col2 = st.columns(2)
            col1.metric("待完成", len(overdue_tasks) + len(today_tasks) + len(upcoming_tasks))
            col2.metric("已完成", len(completed_tasks))

            col1, col2, col3 = st.columns(3)
            col1.metric("已逾期", len(overdue_tasks))
            col2.metric("今日待办", len(today_tasks))
            col3.metric("即将到期", len(upcoming_tasks))

            if overdue_tasks:
                st.warning(f"有 {len(overdue_tasks)} 项养护任务已经逾期，请及时处理。")

            filter_status = st.selectbox(
                "任务筛选",
                ["全部任务", "待完成", "已完成", "已逾期", "今日待办", "即将到期"]
            )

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

                with st.container(border=True):
                    col1, col2 = st.columns([4, 1])

                    with col1:
                        st.write(f"**🌿 {plant_name}：{task_type}**")
                        st.write(f"计划日期：{due_date}")

                        if status == "已完成":
                            st.success("已完成")
                        elif task_date < today:
                            st.error("已逾期")
                        elif task_date == today:
                            st.warning("今日待办")
                        else:
                            st.info("即将到期")

                        if note:
                            st.caption(f"备注：{note}")

                    with col2:
                        if status == "待完成":
                            if st.button(
                                "标记完成",
                                key=f"complete_{task_id}"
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


# ---------- 生长记录 ----------


elif menu == "生长记录":
    import os
    import uuid

    st.subheader("📖 植物生长记录")
    st.write("记录植物的日常变化，积累属于自己的植物成长档案。")

    plants = get_all_plants()

    if not plants:
        st.info("请先添加植物，再创建生长记录。")
    else:
        plant_names = [plant[0] for plant in plants]

        st.markdown("### ➕ 添加生长记录")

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
                placeholder="例如：长出了两片新叶，叶片颜色正常……"
            )

            note = st.text_area(
                "补充备注（选填）"
            )

            growth_image = st.file_uploader(
                "上传成长照片（选填）",
                type=["jpg", "jpeg", "png"]
            )

            submitted = st.form_submit_button("保存生长记录")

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

                        image_name = f"growth_{record_id}_{uuid.uuid4().hex}{file_extension}"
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

        st.divider()

        st.markdown("### 📚 历史生长记录")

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
            st.info("还没有生长记录。")
        else:
            for record in records:
                record_id, plant_name, record_date, growth_status, note = record

                with st.expander(
                    f"🌿 {plant_name} · {record_date}"
                ):
                    st.write(f"**生长情况：** {growth_status}")

                    if note:
                        st.write(f"**补充备注：** {note}")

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
                        st.write("**📷 成长照片：**")

                        for image in images:
                            if os.path.exists(image[0]):
                                st.image(image[0], width=300)
                    else:
                        st.caption("这条记录暂时没有照片。")


# ---------- AI养护顾问 ----------


elif menu == "AI养护顾问":
    st.subheader("🤖 GreenMate AI 养护顾问")
    st.write("选择植物并描述遇到的问题，获取初步养护建议。")

    plants = get_all_plants()

    if not plants:
        st.info("请先添加植物档案，再使用养护顾问。")
    else:
        plant_names = [plant[0] for plant in plants]

        selected_plant = st.selectbox(
            "选择需要咨询的植物",
            plant_names
        )

        plant = get_plant(selected_plant)

        st.markdown("### 🌿 植物档案")

        col1, col2 = st.columns(2)

        with col1:
            st.write(f"**植物名称：** {plant[0]}")
            st.write(f"**植物类型：** {plant[1] or '暂未填写'}")
            st.write(f"**光照需求：** {plant[2] or '暂未填写'}")

        with col2:
            st.write(f"**浇水要求：** {plant[3] or '暂未填写'}")
            st.write(f"**适宜温度：** {plant[4] or '暂未填写'}")

        st.divider()

        st.markdown("### 💬 描述植物遇到的问题")

        problem = st.text_area(
            "请输入问题",
            placeholder="例如：绿萝叶片发黄，可能是什么原因？"
        )

        if st.button("生成养护建议"):
            if not problem.strip():
                st.warning("请先描述植物的问题。")
            else:
                text = problem.strip()
                advice = []

                if any(word in text for word in ["发黄", "黄叶", "变黄"]):
                    advice.append(
                        "叶片发黄可能与浇水不当、光照不适、养分不足或自然老化有关。"
                    )
                    advice.append(
                        "建议先观察土壤干湿情况、光照环境和近期养护变化，不要急着大量浇水或施肥。"
                    )

                if any(word in text for word in ["干枯", "枯萎", "干了"]):
                    advice.append(
                        "叶片干枯或萎蔫可能与缺水、根系状态或环境变化有关。"
                    )
                    advice.append(
                        "可以检查盆土湿度，并观察茎叶是否还有正常生长状态。"
                    )

                if any(word in text for word in ["虫", "虫害", "虫子", "蚜虫"]):
                    advice.append(
                        "可能存在虫害。建议仔细检查叶片正反面、叶柄和嫩芽，观察是否有虫体或异常斑点。"
                    )
                    advice.append(
                        "暂时将出现明显虫害的植物与其他植物适当分开，避免问题扩散。"
                    )

                if any(word in text for word in ["徒长", "长得高", "细长"]):
                    advice.append(
                        "植株徒长可能与光照不足有关，也可能受到品种和生长阶段影响。"
                    )
                    advice.append(
                        "可以结合植物习性，逐步调整光照环境，避免突然暴晒。"
                    )

                if any(word in text for word in ["不长", "生长慢", "没变化"]):
                    advice.append(
                        "生长缓慢可能与季节、光照、温度、根系状态或养分有关。"
                    )
                    advice.append(
                        "建议先检查环境是否适宜，并持续观察一段时间，不要频繁改变养护方式。"
                    )

                if not advice:
                    advice.append(
                        "目前没有匹配到明确的问题类型。建议结合植物档案，检查光照、土壤湿度、温度和叶片状态。"
                    )
                    advice.append(
                        "可以进一步记录症状出现的时间、影响范围和近期养护变化，以便分析原因。"
                    )

                st.markdown("### 💡 养护建议")

                for item in advice:
                    st.write("🌱 " + item)

                st.info(
                    f"本次建议参考了「{selected_plant}」的植物档案。"
                )

                st.caption(
                    "说明：当前为本地规则匹配版智能顾问，并未连接在线大语言模型。"
                    "建议仅供日常观察参考，不能替代专业植物诊断。"
                )

st.divider()
st.caption("GreenMate · 让每一株植物都得到细心照料 🌱")
