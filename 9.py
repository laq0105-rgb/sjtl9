import streamlit as st
import math

# 1. 页面基本配置
st.set_page_config(page_title="补偿反向演算系统", layout="centered")

# 2. 界面样式优化
st.markdown("""
    <style>
    .main { background-color: #fcfcfc; }
    .stNumberInput, .stSelectbox { border-radius: 5px; }
    div[data-testid="metric-container"] {
        background-color: #ffffff;
        border: 1px solid #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
    }
    </style>
    """, unsafe_allow_html=True)

# 3. 标题区
st.markdown("<h2 style='text-align: center; color: #1f2937;'>⚡ 矿热炉补偿反向演算系统</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #6b7280; font-size: 0.9em;'>锦州世纪通力技术标准专用工具</p>", unsafe_allow_html=True)
st.divider()

# 4. 核心指标输入区 (已知参数)
with st.container():
    st.markdown("### **一、 方案核心指标输入**")
    col1, col2 = st.columns(2)
    
    with col1:
        q_eff = st.number_input("总有效容量 Q-Eff (kVar)", value=43139.0, step=10.0)
        q_inst = st.number_input("总安装容量 Q-Inst (kVar)", value=70106.0, step=10.0)
        
    with col2:
        u_term = st.number_input("运行端电压 Uc (V)", value=313.1, step=0.1)
        u_sys = st.number_input("系统常用电压 Us (V)", value=310.0, step=1.0)

st.divider()

# 5. 硬件选型与反推演算
st.markdown("### **二、 硬件配置反推演算**")

# 硬件参数设置
with st.expander("🛠️ 硬件参数调整", expanded=True):
    set_col1, set_col2, set_col3 = st.columns(3)
    with set_col1:
        q_unit = st.number_input("单台电容 (kVar)", value=90.0)
    with set_col2:
        unit_per_step = st.number_input("每路台数", value=6)
    with set_col3:
        i_rated = st.number_input("接触器额流 (A)", value=1800)

# 反推逻辑
q_step = q_unit * unit_per_step  # 单路支路容量
q_phase_inst = q_inst / 3        # 每相安装容量
total_steps_phase = math.ceil(q_phase_inst / q_step)  # 计算所需路数
num_cabinets = math.ceil(total_steps_phase / 6)  # 默认每柜6路反推柜数
actual_total_q = q_step * total_steps_phase * 3  # 物理凑整后的最终容量

# 结果展示卡片
res_col1, res_col2 = st.columns(2)
with res_col1:
    st.metric("演算柜数 (每相)", f"{num_cabinets} 台")
    st.write(f"建议三相总共配置 **{num_cabinets * 3}** 台补偿柜")

with res_col2:
    st.metric("演算路数 (每相)", f"{total_steps_phase} 路")
    st.write(f"单支路规格: **{q_step:.0f} kVar**")

st.info(f"**校验反馈**：基于输入指标，实配总安装容量为 **{actual_total_q:.0f} kVar**。")

st.divider()

# 6. 安全性校核
st.markdown("### **三、 电气安全性能核算**")

# 电流核算 I = Q / (1.732 * Us)
i_step = q_step / (math.sqrt(3) * u_sys / 1000)
load_ratio = (i_step / i_rated) * 100

check_col1, check_col2 = st.columns(2)
with check_col1:
    st.metric("支路运行电流", f"{i_step:.2f} A")
    
with check_col2:
    # 颜色根据负载率动态变化
    delta_val = f"{load_ratio:.1f}%"
    st.metric("接触器负载率", delta_val)

# 自动评估
if load_ratio < 70:
    st.success(f"✅ **安全性评估**：接触器负载率为 {load_ratio:.1f}%，符合协议要求的 <70% 安全裕量。")
else:
    st.warning(f"⚠️ **安全性警告**：负载率已超过 70%，建议增加支路数量以降低单路电流。")

st.divider()
st.caption("注：演算逻辑已对齐《内蒙百特》及《新蒙新材料》技术协议标准。")
