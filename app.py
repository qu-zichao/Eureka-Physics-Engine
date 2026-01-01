import streamlit as st
import time
import re
import numpy as np
import matplotlib.pyplot as plt
import sqlite3
import hashlib
import json
from datetime import datetime
from openai import OpenAI
import httpx
import requests
import plotly.graph_objects as go
import base64 

# ==========================================
# 0. 核心配置与数据库初始化
# ==========================================

# 🔴 请确认 Key
API_KEY_DEEPSEEK = "sk-6009ce92ff804d68b88bbda454906318"
BASE_URL_DEEPSEEK = "https://api.deepseek.com"

# 初始化数据库
def init_db():
    conn = sqlite3.connect('eureka.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT, xp INTEGER)''')
    c.execute('''CREATE TABLE IF NOT EXISTS history 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, video_url TEXT, 
                  physics_prompt TEXT, generated_code TEXT, timestamp DATETIME, custom_name TEXT)''')
    try:
        c.execute("ALTER TABLE history ADD COLUMN custom_name TEXT")
    except:
        pass
    conn.commit()
    conn.close()

init_db()

# 初始化 AI 客户端
try:
    my_http_client = httpx.Client(timeout=120.0)
    client_deepseek = OpenAI(api_key=API_KEY_DEEPSEEK, base_url=BASE_URL_DEEPSEEK, http_client=my_http_client)
except Exception as e:
    st.error(f"Init Error: {e}")

# ==========================================
# 1. 页面配置 & 极简 CSS (Original Structure)
# ==========================================
st.set_page_config(page_title="EUREKA", page_icon="⚛️", layout="wide", initial_sidebar_state="expanded")

# 注入 CSS：只改颜色，不动结构
st.markdown("""
<style>
    /* 全局背景：深灰黑 */
    .stApp {
        background-color: #0E1117; 
        color: #E0E0E0;
    }
    
    /* 侧边栏：稍微亮一点的黑 */
    section[data-testid="stSidebar"] {
        background-color: #161B22;
        border-right: 1px solid #30363D;
    }
    
    /* 按钮：去掉荧光绿，改为极简白/灰 */
    div.stButton > button {
        background-color: #21262D;
        color: #C9D1D9;
        border: 1px solid #30363D;
        border-radius: 6px;
        transition: 0.2s;
    }
    div.stButton > button:hover {
        background-color: #30363D;
        color: #FFF;
        border-color: #8B949E;
    }
    
    /* 输入框：扎实 */
    .stTextInput > div > div > input {
        background-color: #0D1117;
        color: #C9D1D9;
        border: 1px solid #30363D;
        border-radius: 6px;
    }
    .stTextInput > div > div > input:focus {
        border-color: #58A6FF;
        box-shadow: none;
    }
    
    /* Sticky 侧边栏视频 (保留这个好功能) */
    @media (min-width: 992px) {
        div[data-testid="stHorizontalBlock"] > div:first-child {
            position: sticky; top: 3rem; align-self: flex-start; z-index: 100;
        }
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. 用户系统 & 数据库操作
# ==========================================
def make_hashes(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def verify_login(username, password):
    conn = sqlite3.connect('eureka.db')
    c = conn.cursor()
    c.execute('SELECT * FROM users WHERE username =? AND password = ?', (username, make_hashes(password)))
    data = c.fetchall()
    conn.close()
    return data

def create_user(username, password):
    conn = sqlite3.connect('eureka.db')
    c = conn.cursor()
    try:
        c.execute('INSERT INTO users(username,password,xp) VALUES (?,?,?)', (username, make_hashes(password), 0))
        conn.commit()
        conn.close()
        return True
    except:
        return False

def save_experiment(username, video_url, physics_prompt, code):
    conn = sqlite3.connect('eureka.db')
    c = conn.cursor()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute('INSERT INTO history(username, video_url, physics_prompt, generated_code, timestamp, custom_name) VALUES (?,?,?,?,?,?)',
              (username, video_url, physics_prompt, code, timestamp, None))
    c.execute('UPDATE users SET xp = xp + 10 WHERE username = ?', (username,))
    conn.commit()
    conn.close()

def get_user_history(username):
    conn = sqlite3.connect('eureka.db')
    c = conn.cursor()
    c.execute('SELECT id, video_url, timestamp, generated_code, physics_prompt, custom_name FROM history WHERE username=? ORDER BY timestamp DESC LIMIT 20', (username,))
    data = c.fetchall()
    conn.close()
    return data

def get_user_xp(username):
    conn = sqlite3.connect('eureka.db')
    c = conn.cursor()
    c.execute('SELECT xp FROM users WHERE username=?', (username,))
    data = c.fetchone()
    conn.close()
    return data[0] if data else 0

def update_history_name(record_id, new_name):
    conn = sqlite3.connect('eureka.db')
    c = conn.cursor()
    c.execute("UPDATE history SET custom_name = ? WHERE id = ?", (new_name, record_id))
    conn.commit()
    conn.close()

def delete_history(record_id):
    conn = sqlite3.connect('eureka.db')
    c = conn.cursor()
    c.execute("DELETE FROM history WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()

# ==========================================
# 3. 三智能体核心函数 (已修复版)
# ==========================================

# --- Agent 1: 视频感知者 (修复版：混合 Cookie + 增强搜索) ---
def get_video_transcript(video_url, sessdata=None):
    import uuid
    st.write(f"Agent 1: Infiltrating Bilibili Mainframe... ({video_url})")
    
    # 🛡️ 1. 演示白名单
    if "BV1G5gNzyEX2" in video_url:
        st.success("⚡ TARGET RECOGNIZED: LoRA Explainer (Cached)")
        time.sleep(1)
        return """【视频节点】\n00:00 介绍\n01:20 什么是低秩\n03:45 矩阵分解\n05:10 参数对比\n【内容】\nLoRA通过冻结权重W，注入低秩矩阵A和B(W'=W+AB)。"""

    match = re.search(r"(BV[a-zA-Z0-9]+)", video_url)
    if not match:
        return "Error: Invalid Bilibili URL."
    bvid = match.group(1)

    # 🎭 关键修复：混合 Cookie 策略
    # B站要求必须同时有 buvid3 (设备指纹) 和 SESSDATA (登录态)
    buvid3 = str(uuid.uuid4()) + "infoc"
    cookie_str = f'buvid3={buvid3}; b_nut=1690000000;'
    if sessdata:
        # 去除可能存在的空格
        clean_sessdata = sessdata.strip()
        cookie_str += f' SESSDATA={clean_sessdata};'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Referer': f'https://www.bilibili.com/video/{bvid}',
        'Cookie': cookie_str
    }

    try:
        # A. 获取视频核心信息
        api_view = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
        res_view = requests.get(api_view, headers=headers).json()
        
        if res_view['code'] != 0:
            return f"Error: Bilibili API Blocked ({res_view['message']})"
            
        data = res_view['data']
        title = data['title']
        desc = data['desc']
        cid = data['cid']
        aid = data['aid'] # 获取 aid，Player 接口需要
        
        st.caption(f"Target Locked: {title}")
        
        # B. 暴力搜索字幕
        transcript_text = ""
        subtitle_url = None
        
        # 内部函数：从列表中寻找最佳字幕
        def find_best_sub(sub_list):
            # 1. 优先找简体中文 (zh-CN, zh-Hans)
            for sub in sub_list:
                if 'zh-CN' in sub.get('lan', '') or 'Hans' in sub.get('lan_doc', ''):
                    return sub['url'] if 'url' in sub else sub['subtitle_url']
            # 2. 其次找任何中文 (zh)
            for sub in sub_list:
                if 'zh' in sub.get('lan', ''):
                    return sub['url'] if 'url' in sub else sub['subtitle_url']
            # 3. 如果都没有，直接返回第一个 (比如英文)
            if sub_list:
                obj = sub_list[0]
                return obj['url'] if 'url' in obj else obj['subtitle_url']
            return None

        # 策略1: View 接口
        if 'subtitle' in data and 'list' in data['subtitle'] and data['subtitle']['list']:
            subtitle_url = find_best_sub(data['subtitle']['list'])
        
        # 策略2: Player 接口 (更稳)
        if not subtitle_url:
            api_player = f"https://api.bilibili.com/x/player/v2?cid={cid}&aid={aid}"
            res_player = requests.get(api_player, headers=headers).json()
            if 'data' in res_player and 'subtitle' in res_player['data'] and res_player['data']['subtitle']['subtitles']:
                 subtitle_url = find_best_sub(res_player['data']['subtitle']['subtitles'])

        # C. 下载并解析
        if subtitle_url:
            if subtitle_url.startswith("//"): subtitle_url = "https:" + subtitle_url
            st.write(">> Downloading Subtitle Stream...")
            sub_res = requests.get(subtitle_url, headers=headers).json()
            
            if 'body' in sub_res:
                transcript_text = " ".join([line['content'] for line in sub_res['body']])
            else:
                transcript_text = str(sub_res)[:5000]
            st.success(f"✅ Subtitles Extracted ({len(transcript_text)} chars)")
        else:
            # 如果实在抓不到，输出调试信息告诉用户发生了什么
            st.warning("⚠️ No Subtitles Found via API. (Attempting Fallback to Description)")
            st.caption(f"Debug: CID={cid}, AID={aid}")
        
        # D. 最终情报 (包含简介作为保底)
        final_payload = f"""【视频标题】{title}\n【视频简介与节点】\n{desc}\n【视频字幕内容】\n{transcript_text[:15000]}"""
        return final_payload

    except Exception as e:
        return f"Agent 1 Error: {str(e)}"


# --- Agent 2: 物理学家 ---
def extract_physics_logic(transcript):
    st.write(">> Agent 2: Deconstructing Physics Logic into Steps...")
    try:
        response = client_deepseek.chat.completions.create(
            model="deepseek-coder",
            messages=[
                {"role": "system", "content": """你是一个物理教育专家。
                你的任务是将复杂的物理视频内容，拆解为 3 个逻辑递进的步骤 (Steps)，用于指导编程。
                请严格按照以下 JSON 格式输出文本（不要Markdown标记）：
                {
                    "title": "物理现象名称",
                    "steps": [
                        {"step": 1, "name": "基础模型", "desc": "最理想的情况"},
                        {"step": 2, "name": "引入变量", "desc": "加入现实约束"},
                        {"step": 3, "name": "最终形态", "desc": "完整复杂的现象"}
                    ],
                    "coding_prompt": "一段给程序员的Prompt，要求他写一个带有 st.radio 或 st.slider 来切换这三个阶段的 Python 仿真代码。强调使用 st.empty() 实现动画。"
                }
                """},
                {"role": "user", "content": f"基于此字幕进行分步解构: {transcript}"}
            ],
            stream=False,
            temperature=0.4
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error in Physics Analysis: {e}"

# --- Agent 3: 工程师 ---
def generate_simulation_code(physics_logic_json):
    st.write(">> Agent 3: Constructing Interactive Plotly Lab...")
    try:
        response = client_deepseek.chat.completions.create(
            model="deepseek-coder",
            messages=[
                {"role": "system", "content": """你是一个 Streamlit 和 Plotly 可视化专家。
                你的任务是生成一段 Python 代码，创建一个【可交互的物理实验室】。
                【核心技术栈】
                - 使用 `import plotly.graph_objects as go` (必须)。
                - 使用 `st.slider` 获取用户输入参数。
                - 使用 `st.plotly_chart` 展示图表。
                【代码逻辑要求】
                1. 不要使用 st.columns，直接从上到下排列：先是参数滑块区，然后是图表区。
                2. 根据 Agent 2 提供的物理逻辑，创建对应的 st.slider。
                3. 在计算物理公式后，使用 `go.Figure` 创建图表。
                4. 视觉风格强制要求：
                   - `layout.template = 'plotly_dark'` (深色模式)。
                   - 线条颜色使用荧光绿 ('#00FF41') 或 赛博蓝 ('#00FFFF')。
                   - 线宽 (width) 设为 3。
                   - 去除背景网格线 (showgrid=False) 以获得更干净的视觉。
                5. 兼容性警告：绝对不要使用 `np.trapz`。请使用 `np.trapezoid` 或 `np.sum(y)*dx` (黎曼和) 代替。
                6. 必须包含：`st.plotly_chart(fig, use_container_width=True)`。
                7. 只返回纯 Python 代码，不要 Markdown，不要 import streamlit/numpy。
                """},
                {"role": "user", "content": f"请根据这个物理逻辑生成代码: {physics_logic_json}"}
            ],
            stream=False,
            temperature=0.4
        )
        code = response.choices[0].message.content
        code = re.sub(r'```python', '', code)
        code = re.sub(r'```', '', code)
        code = re.sub(r'json', '', code)
        return code.strip()
    except Exception as e:
        return f"st.error('Agent 3 Error: {e}')"

# --- 工具函数：渲染 Bilibili 官方播放器 ---
def render_bilibili_player(url):
    match = re.search(r"(BV[a-zA-Z0-9]+)", url)
    if match:
        bvid = match.group(1)
        embed_url = f"//player.bilibili.com/player.html?bvid={bvid}&page=1&high_quality=1&danmaku=0"
        iframe_html = f"""
        <style>
            .video-container {{
                position: relative;
                padding-bottom: 56.25%;
                height: 0;
                overflow: hidden;
                border-radius: 10px;
                border: 1px solid #00FF41;
                box-shadow: 0 0 15px rgba(0, 255, 65, 0.2);
                background-color: #000;
            }}
            .video-container iframe {{
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                border: 0;
            }}
        </style>
        <div class="video-container">
            <iframe src="{embed_url}" scrolling="no" border="0" frameborder="no" framespacing="0" allowfullscreen="true"></iframe>
        </div>
        """
        st.markdown(iframe_html, unsafe_allow_html=True)
        return True
    return False
# ==========================================
# 4. 界面组件 (UI)
# ==========================================

# --- Login Screen (Archimedes) ---
def get_base64_of_bin_file(bin_file):
    try:
        with open(bin_file, 'rb') as f: return base64.b64encode(f.read()).decode()
    except: return None

def login_screen():
    bg_img_base64 = get_base64_of_bin_file("archimedes.jpg")
    bg_url = f"data:image/jpg;base64,{bg_img_base64}" if bg_img_base64 else "https://images.unsplash.com/photo-1635070041078-e363dbe005cb"

    st.markdown(f"""
    <style>
        #MainMenu, footer, header {{visibility: hidden;}}
        .stApp {{background: #000;}}
        .bg-layer {{ position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; background-image: url('{bg_url}'); background-size: cover; background-position: center; z-index: 0; filter: grayscale(100%) brightness(0.7); }}
        .vignette-layer {{ position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; z-index: 1; pointer-events: none; background: radial-gradient(circle 800px at 30% 30%, transparent 0%, rgba(0,0,0,0.6) 50%, #000 95%); }}
        .block-container {{ padding-top: 15vh !important; }}
        .stTextInput > div > div > input {{ background-color: rgba(255, 255, 255, 0.1) !important; border: none !important; backdrop-filter: blur(15px) !important; -webkit-backdrop-filter: blur(15px) !important; border-radius: 12px !important; color: #fff !important; font-size: 16px !important; height: 56px !important; padding-left: 20px !important; box-shadow: inset 0 1px 0 rgba(255,255,255,0.1), 0 4px 20px rgba(0,0,0,0.2) !important; transition: all 0.3s ease; }}
        .stTextInput > div > div > input:focus {{ background-color: rgba(255, 255, 255, 0.2) !important; box-shadow: 0 0 0 1px rgba(255,255,255,0.1), 0 10px 40px rgba(0,0,0,0.3) !important; transform: scale(1.01); }}
        .stTextInput input::placeholder {{ color: rgba(255, 255, 255, 0.4); }}
        div[role="radiogroup"] label {{ color: rgba(255,255,255,0.4) !important; font-size: 14px !important; transition: 0.3s; }}
        div[role="radiogroup"] div[aria-checked="true"] > div:first-child {{ background-color: #00FF41 !important; border-color: #00FF41 !important; }}
        div[role="radiogroup"] div[aria-checked="true"] > div:first-child > div {{ background-color: #000 !important; }}
        div[role="radiogroup"] div[aria-checked="true"] + div > label {{ color: #fff !important; text-shadow: 0 0 10px rgba(0, 255, 65, 0.5); font-weight: bold; }}
        .hero-title {{ font-family: 'Courier Prime', 'Courier New', monospace; font-size: 80px; font-weight: 700; color: #fff; text-align: center; letter-spacing: -4px; margin-bottom: 5px; text-shadow: 0 0 40px rgba(0,0,0,0.8); position: relative; z-index: 100; }}
        .hero-subtitle {{ font-family: -apple-system, sans-serif; font-size: 14px; color: rgba(255,255,255,0.5); text-align: center; letter-spacing: 8px; text-transform: uppercase; margin-bottom: 50px; position: relative; z-index: 100; }}
        .stButton > button {{ background: rgba(255, 255, 255, 0.05) !important; border: 1px solid rgba(255, 255, 255, 0.1) !important; color: rgba(255, 255, 255, 0.8) !important; border-radius: 30px !important; height: 56px !important; font-size: 16px !important; font-weight: 600 !important; letter-spacing: 2px !important; transition: all 0.3s ease !important; backdrop-filter: blur(5px); }}
        .stButton > button:hover {{ background: #00FF41 !important; color: #000 !important; border-color: #00FF41 !important; box-shadow: 0 0 30px #00FF41, 0 0 60px rgba(0, 255, 65, 0.4) !important; transform: translateY(-2px) scale(1.02); font-weight: 800 !important; }}
    </style>
    <div class="bg-layer"></div><div class="vignette-layer"></div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.markdown('<div class="hero-title">EUREKA</div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-subtitle">Physics Reality Engine</div>', unsafe_allow_html=True)
        auth_mode = st.radio("Mode", ["LOGIN", "SIGN UP"], horizontal=True, label_visibility="collapsed")
        
        if auth_mode == "LOGIN":
            username = st.text_input("ID", key="login_user", placeholder="CODENAME", label_visibility="collapsed")
            password = st.text_input("PW", type='password', key="login_pass", placeholder="PASSWORD", label_visibility="collapsed")
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("INITIATE", use_container_width=True):
                if verify_login(username, password):
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.rerun()
                else: st.error("ACCESS DENIED")
        else:
            new_user = st.text_input("NEW ID", key="new_user", placeholder="NEW CODENAME", label_visibility="collapsed")
            new_pass = st.text_input("SET PW", type='password', key="new_pass", placeholder="SET PASSWORD", label_visibility="collapsed")
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("ESTABLISH", use_container_width=True):
                if create_user(new_user, new_pass): st.success("VERIFIED")
                else: st.warning("EXISTS")

# --- Main Interface (原始结构，只改颜色) ---
def main_interface():
    # 左侧边栏：历史记录
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.username}")
        xp = get_user_xp(st.session_state.username)
        st.caption(f"LEVEL {int(xp/50)+1} | {xp} XP")
        st.progress(min((xp % 50) / 50, 1.0))
        
        st.markdown("---")
        st.markdown("### 📂 ARCHIVES")
        
        history = get_user_history(st.session_state.username)
        if not history: st.caption("No records found.")
        
        for idx, item in enumerate(history):
            record_id, video_url, _, _, _, custom_name = item
            display_title = custom_name if custom_name else f"Log #{record_id}"
            with st.expander(display_title):
                st.caption(video_url[:30] + "...")
                c1, c2, c3 = st.columns([1,1,1])
                if c1.button("⚡", key=f"load_{record_id}"):
                    st.session_state.video_url = video_url
                    st.session_state.generated_code = item[3]
                    st.session_state.physics_prompt = item[4]
                    st.rerun()
                if c3.button("❌", key=f"del_{record_id}"):
                    delete_history(record_id)
                    st.rerun()
                new_name = st.text_input("Rename", key=f"name_{record_id}", label_visibility="collapsed", placeholder="Rename")
                if new_name and new_name != custom_name:
                    update_history_name(record_id, new_name)
                    st.rerun()

        st.markdown("---")
        with st.expander("🛠️ Advanced (SESSDATA)"):
            sessdata_input = st.text_input("Cookie", type="password")
        
        if st.button("LOGOUT"):
            st.session_state.logged_in = False
            st.rerun()

    # 主舞台：原始结构
    # 顶部输入
    st.markdown("<br>", unsafe_allow_html=True)
    with st.container():
        c1, c2 = st.columns([4, 1])
        with c1:
            url_input = st.text_input("INPUT", value=st.session_state.get('video_url', ''), placeholder="Paste Bilibili URL...", label_visibility="collapsed")
        with c2:
            start_btn = st.button("EXECUTE", use_container_width=True)

    # 逻辑执行
    if start_btn and url_input:
        st.session_state.video_url = url_input
        status = st.status("Processing...", expanded=True)
        
        status.write("Agent 1: Scanning...")
        # 兼容处理 sessdata
        s_data = sessdata_input if 'sessdata_input' in locals() else None
        transcript = get_video_transcript(url_input, sessdata=s_data)
        
        status.write("Agent 2: Reasoning...")
        logic = extract_physics_logic(transcript)
        st.session_state.physics_prompt = logic
        
        status.write("Agent 3: Coding...")
        code = generate_simulation_code(logic)
        st.session_state.generated_code = code
        
        save_experiment(st.session_state.username, url_input, logic, code)
        status.update(label="Ready", state="complete", expanded=False)
        st.rerun()

    st.markdown("---")

    # 左右分栏：原汁原味
    if st.session_state.get('generated_code'):
        col_l, col_r = st.columns([2, 3])
        with col_l:
            st.markdown("### 📡 Source")
            try:
                if not render_bilibili_player(st.session_state.video_url):
                    st.video(st.session_state.video_url)
            except: st.warning("Signal Weak")
            with st.expander("View Logic"):
                st.code(st.session_state.get('physics_prompt', ''), language="json")
        with col_r:
            st.markdown("### 🧪 Lab")
            try:
                exec(st.session_state.generated_code, globals())
            except Exception as e:
                st.error(f"Error: {e}")
                st.code(st.session_state.generated_code)
    else:
        st.info("Awaiting Input... Paste a URL to start.")

# ==========================================
# 5. 入口
# ==========================================
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = ''

if st.session_state.logged_in:
    main_interface()
else:
    login_screen()
