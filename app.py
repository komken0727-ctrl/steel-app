import streamlit as st
import numpy as np
import plotly.graph_objects as go
import math

st.set_page_config(layout="wide")
st.title("鋼材計算ツール（1点集中荷重）")

# --- H鋼データ（実務近似）
steel_data = {
    "H100": {"w": 17.2, "Z": 76.5, "I": 1.71e-5},
    "H150": {"w": 31.5, "Z": 219, "I": 6.64e-5},
    "H200": {"w": 49.9, "Z": 472, "I": 2.06e-4},
    "H250": {"w": 72.4, "Z": 867, "I": 5.23e-4},
    "H300": {"w": 94.0, "Z": 1360, "I": 1.08e-3},
}

# --- 入力UI
col1, col2 = st.columns(2)

with col1:
    section = st.selectbox("鋼材サイズ", list(steel_data.keys()))
L = st.slider("スパン (m)", 0.1, 10.0, 0.0, 0.1)
spacing = st.slider("梁間隔 (m)", 0.1, 5.0, 1.0, 0.1)
width = st.slider("載荷幅 (m)", 0.1, 10.0, 3.0, 0.1)
P_total = st.number_input("総荷重 (kg)", value=0.0, step=100.0)
# --- データ取得
w = steel_data[section]["w"]   # kg/m
Z = steel_data[section]["Z"]   # cm3
I = steel_data[section]["I"]   # m4
# --- 入力チェック（ここに入れる）
if L == 0 or spacing == 0 or width == 0 or P_total == 0:
    st.warning("値を入力してください")
    st.stop()

# --- 梁本数
n = max(1, int(width / spacing))
P = P_total / n

# =========================
# ■ 応力計算（kg・cm系）
# =========================
L_cm = L * 100
w_cm = w / 100

M1 = (1/8) * w_cm * L_cm**2
M2 = (1/4) * P * L_cm
M = M1 + M2

sigma = M / Z
LIMIT = 1400

# =========================
# ■ 表示（途中計算）
# =========================
st.subheader("① 曲げモーメント（途中計算）")
st.write(f"M1（自重）= 1/8 × {w_cm:.3f} × {L_cm}² = {M1:,.0f} kg・cm")
st.write(f"M2（荷重）= 1/4 × {P:,.0f} × {L_cm} = {M2:,.0f} kg・cm")
st.write(f"合計 M = {M:,.0f} kg・cm")

st.subheader("② 応力")
st.write(f"σ = {sigma:,.0f} kg/cm²")

if sigma <= LIMIT:
    st.success("OK（許容応力以内）")
else:
    st.error("NG（許容応力超過）")

# =========================
# ■ 本数
# =========================
required_n = math.ceil(sigma / LIMIT)

st.subheader("③ 本数")
st.write(f"必要本数：{required_n} 本以上")
st.write(f"現在本数：{n} 本")

# =========================
# ■ たわみ（物理）
# =========================
st.subheader("④ たわみ")

E = 2.05e11
P_N = P * 9.81

# 最大たわみ
delta_max = (P_N * L**3) / (48 * E * I * n)
st.write(f"最大たわみ：{delta_max*1000:.2f} mm")

# たわみ制限
limit = L / 250
if delta_max <= limit:
    st.success("たわみ OK（L/250以内）")
else:
    st.error("たわみ NG（制限超過）")

# =========================
# ■ アニメーション
# =========================
x = np.linspace(0, L, 200)

def deflection(x, load):
    return (load * x * (L**3 - 2*L*x**2 + x**3)) / (48 * E * I * n)

frames = []
for i in range(20):
    y = -deflection(x, P_N * i / 20) * 50
    frames.append(go.Frame(
        data=[go.Scatter(x=x, y=y)]
    ))

fig = go.Figure(
    data=[go.Scatter(x=x, y=[0]*len(x))],
    frames=frames
)

fig.update_layout(
    title="たわみアニメーション",
    updatemenus=[{
        "type": "buttons",
        "buttons": [{
            "label": "▶ 再生",
            "method": "animate",
            "args": [None]
        }]
    }]
)

st.plotly_chart(fig, use_container_width=True)