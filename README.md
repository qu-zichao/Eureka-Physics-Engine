 ⚛️ Eureka: Physics Reality Engine

<div align="center">
  <img src="archimedes.jpg" width="100%" height="auto" style="border-radius: 10px; opacity: 0.8;">
  
  <h1>Don't just watch the laws of physics. <br> Play with them.</h1>
  
  <p>
    <a href="https://your-streamlit-app-link.com">
      <img src="https://img.shields.io/badge/Live%20Demo-Launch%20Eureka-00FF41?style=for-the-badge&logo=streamlit" alt="Live Demo">
    </a>
    <a href="#setup">
      <img src="https://img.shields.io/badge/Build-Run%20Locally-white?style=for-the-badge&logo=python" alt="Run Locally">
    </a>
  </p>
  
  <p>
    <strong>Hackathon Tag:</strong> <code>#IntuitionX S1</code> | <code>#抖音AI创作者计划</code>
  </p>
</div>

---

## 1. 为什么我们需要 Eureka？(The Why)

### 🚨 告别“知识色情片” (End Knowledge Pornography)
我们生活在一个“知识色情片”泛滥的时代。
在 TikTok 和 Bilibili，每天有数亿人观看炫酷的科普视频——卢瑟福散射的粒子乱飞、三体运动的混沌轨迹、流体力学的绚丽色彩。
用户看着特效，产生了一种“我懂了”的**高潮幻觉**。
**但当视频结束，屏幕熄灭，大脑一片空白。**

> **痛点：** 视频是线性的、被动的；而真正的物理理解是非线性的、主动的。

### 💡 我们的解决方案 (The Solution)
**Eureka (尤里卡)** 是一个 **Video-to-Code (视频转代码)** 的 AI 引擎。
它不生产内容，它将视频内容**重构**为探究能力。它实时“解构”正在播放的科普视频，自动提取数学模型，并即时生成一个**可交互的、参数化的虚拟实验室**。

---

## 2. 核心哲学：退步式递进 (Regressive Progressive Thinking)

Eureka 不仅仅是生成一个结果，它模拟的是一个物理学家的**思维路径**。
真正的理解，不是一上来就看懂复杂的公式，而是从最基础的模型开始，逐步增加变量。

**Eureka 的体验流程：**

1.  **Step 1: 基础模型 (The Skeleton)** - 剥离所有干扰，只看最核心的力学关系（如：理想真空中的自由落体）。
2.  **Step 2: 引入变量 (The Flesh)** - 加入现实约束（如：加入空气阻力 $f=kv$）。
3.  **Step 3: 最终形态 (The Soul)** - 叠加复杂场（如：加入侧向风力或电磁场），完成对现实的逼近。

**这就是“解构”。让用户亲手把玩参数，在调整 $g$ (重力) 和 $q$ (电荷) 的过程中，完成费曼学习法的数字化闭环。**

---

## 3. AI 架构：三体协作系统 (The 3-Agent Architecture)

我们构建了一个自动化的 Pipeline，由三个专职 Agent 协作完成从“像素”到“逻辑”的炼金术。

| Agent | 代号 | 职责 (Role) | 核心能力 (Capability) |
| :--- | :--- | :--- | :--- |
| **Agent 1** | **👀 感知者**<br>(The Parser) | **情报收集** | 基于混合 Cookie 策略突破反爬，结合 OCR 与 ASR 技术，将非结构化的视频流转化为结构化的**全文本脚本**。 |
| **Agent 2** | **🧠 物理学家**<br>(The Physicist) | **逻辑解构** | 具备深层物理知识。从脚本中识别物理模型（如“带电粒子在磁场运动”），提取关键变量 ($B, v, R$)，并输出**分步推导逻辑 JSON**。 |
| **Agent 3** | **👷‍♂️ 工程师**<br>(The Builder) | **现实构建** | 具备 Python/Streamlit 编程能力。接收参数表，编写 `st.slider` 和 `plotly` 代码，构建**可交互的实验室**。 |

---

## 4. 技术栈 (Tech Stack)

*   **Frontend**: `Streamlit` (极简主义 UI，液态玻璃质感)
*   **LLM Core**: `DeepSeek-V3` (通过 OpenAI SDK 调用，强大的逻辑推理能力)
*   **Visualization**: `Plotly` (高性能交互式图表) / `Matplotlib`
*   **Network**: `Httpx` + `Requests` (高并发异步爬虫)
*   **Design**: Apple Human Interface Guidelines (SaaS 风格 + 沉浸式暗黑模式)

---

## 5. 快速启动 (Quick Start)

想要在本地体验 Eureka 时刻？

### 1. 克隆仓库
bash
git clone https://github.com/YourUsername/Eureka-Physics-Engine.git
cd Eureka-Physics-Engine
2. 安装依赖
bash
pip install -r requirements.txt
3. 配置 API Key
在 app.py 中填入你的 DeepSeek 或 OpenAI API Key：

python
API_KEY_DEEPSEEK = "sk-your-key-here"


4. 启动引擎
bash
streamlit run app.py
6. 演示截图 (Gallery)
🌌 沉浸式启动台 (The Launchpad)
阿基米德的凝视。鼠标移动探索未知的物理世界。
(此处建议放你的登录界面截图)

🧪 视频与仿真同屏 (Split View)
左侧是知识的输入，右侧是真理的验证。
(此处建议放你的主界面截图，展示左边B站视频，右边 Plotly 图表)

7. 商业价值 (Business Value)
对用户：从“看客”变“玩家”。彻底终结“眼睛学会了手没会”的困境。

对平台：资产升维。将存量的千万级科普视频，从“一次性消费品”转化为“可重复使用的教育软件库”。用户停留时长预计从 3 分钟提升至 15 分钟+。
