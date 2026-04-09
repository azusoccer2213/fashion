import streamlit as st
from PIL import Image
from rembg import remove
import io

# ページ設定
st.set_page_config(page_title="AI Fashion Studio", layout="centered")

st.title("👗 AI Digital Closet")
st.write("スマホで撮って、自分だけのアバターを作ろう")

# --- 画像処理エンジン ---
def process_img(uploaded_file):
    if uploaded_file is not None:
        img = Image.open(uploaded_file).convert("RGBA")
        with st.spinner("AIが背景を削除中..."):
            no_bg = remove(img)
        return no_bg.crop(no_bg.getbbox())
    return None

# --- サイドバー：アップロード ---
with st.sidebar:
    st.header("📸 撮影・アップロード")
    f_file = st.file_uploader("1. 顔を撮る", type=['png', 'jpg', 'jpeg'])
    t_file = st.file_uploader("2. トップスを撮る", type=['png', 'jpg', 'jpeg'])
    b_file = st.file_uploader("3. ボトムスを撮る", type=['png', 'jpg', 'jpeg'])

# データ保持
if "face" not in st.session_state: st.session_state.face = None
if "top" not in st.session_state: st.session_state.top = None
if "bottom" not in st.session_state: st.session_state.bottom = None

if f_file: st.session_state.face = process_img(f_file)
if t_file: st.session_state.top = process_img(t_file)
if b_file: st.session_state.bottom = process_img(b_file)

# --- メイン：UIと合成 ---
st.header("🎨 フィッティング")

# レイヤー順序の選択
order = st.radio("重ね順", ["上を前に (Tuck Out)", "下を前に (Tuck In)"], horizontal=True)

# 調整スライダー（スマホでも動かしやすいよう、expanderに収納）
with st.expander("📏 サイズ・位置を微調整"):
    f_s = st.slider("顔サイズ", 0.5, 2.0, 1.0)
    f_y = st.slider("顔位置Y", 0, 300, 80)
    st.divider()
    t_s = st.slider("上サイズ", 0.5, 2.5, 1.3)
    t_x = st.slider("上位置X", 0, 512, 165)
    t_y = st.slider("上位置Y", 0, 512, 155)
    st.divider()
    b_s = st.slider("下サイズ", 0.5, 2.5, 1.1)
    b_x = st.slider("下位置X", 0, 512, 175)
    b_y = st.slider("下位置Y", 0, 512, 300)

# 合成ロジック
try:
    canvas = Image.open('avatar_body.png').convert("RGBA")
except:
    canvas = Image.new("RGBA", (512, 512), (255, 245, 235, 255))

def get_res(img, scale):
    tw = int(140 * scale)
    return img.resize((tw, int(tw * (img.size[1]/img.size[0]))), Image.Resampling.LANCZOS)

# 描画
if st.session_state.face:
    res = get_res(st.session_state.face, f_s)
    canvas.alpha_composite(res, dest=((512 - res.width) // 2, f_y))

items = [("bottom", b_s, b_x, b_y), ("top", t_s, t_x, t_y)] if order == "上を前に (Tuck Out)" else [("top", t_s, t_x, t_y), ("bottom", b_s, b_x, b_y)]

for k, s, x, y in items:
    img = st.session_state.get(k)
    if img:
        res = get_res(img, s)
        canvas.alpha_composite(res, dest=(x, y))

st.image(canvas, use_container_width=True)