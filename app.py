import streamlit as st
import pandas as pd
import json
from datetime import datetime, timedelta
import gspread
from google.oauth2.service_account import Credentials

# --- 設定 ---
st.set_page_config(page_title="ドリームパーク・プランナー", layout="wide")

# --- ディズニー風カスタムCSS ---
st.markdown("""
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Dancing+Script:wght@700&family=Noto+Sans+JP:wght@400;700&display=swap" rel="stylesheet">
    <style>
    .stApp { background-color: #fdfaf0; }
    h1, h2, h3, .main-title { color: #001540 !important; font-family: 'Noto Sans JP', sans-serif; }
    .title-disney { font-family: 'Dancing Script', cursive; font-size: 3.5rem !important; color: #D4AF37 !important; text-shadow: 2px 2px 4px rgba(0,0,0,0.1); text-align: center; margin-bottom: 0.5rem; }
    .stButton > button, div[data-testid="stFormSubmitButton"] > button { background: #001540 !important; color: #ffffff !important; border: 2px solid #D4AF37 !important; border-radius: 20px; font-weight: bold; box-shadow: 0 4px 10px rgba(0, 21, 64, 0.3); transition: all 0.3s; }
    .stButton > button *, div[data-testid="stFormSubmitButton"] > button * { color: #ffffff !important; font-weight: bold !important; }
    .stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover { background: #002866 !important; border-color: #F5E050 !important; transform: translateY(-2px); box-shadow: 0 6px 15px rgba(0, 21, 64, 0.5); }
    .stForm { background-color: white; border-radius: 20px !important; padding: 25px !important; border: 2px solid #f0e6d2 !important; box-shadow: 0 8px 30px rgba(0,0,0,0.05); }
    .stForm label, div[data-testid="stForm"] p { color: #001540 !important; font-weight: bold; }
    .stTextInput input, .stNumberInput input, .stTextArea textarea, .stSelectbox select, div[data-baseweb="select"] { color: #001540 !important; background-color: #ffffff !important; }
    </style>
    """, unsafe_allow_html=True)

CATEGORIES = ["アトラクション", "ショー / パレード", "グッズ", "食事", "その他"]
CATEGORY_STYLE = {
    "アトラクション": {"color": "#4A90E2", "emoji": "🎢"},
    "ショー / パレード": {"color": "#9013FE", "emoji": "🎉"},
    "グッズ": {"color": "#F5A623", "emoji": "🎁"},
    "食事": {"color": "#D0021B", "emoji": "🍔"},
    "その他": {"color": "#32CD32", "emoji": "📍"}
}

# --- Google Sheets連携（クラウド化の心臓部） ---
SPREADSHEET_ID = st.secrets["SPREADSHEET_ID"]
HEADERS = ["id", "title", "category", "start", "end", "duration", "location", "memo"]

@st.cache_resource
def get_gspread_client():
    creds_dict = json.loads(st.secrets["gcp_service_account_json"])
    scopes = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
    creds = Credentials.from_service_account_info(creds_dict, scopes=scopes)
    return gspread.authorize(creds)

def load_data():
    try:
        client = get_gspread_client()
        sheet = client.open_by_key(SPREADSHEET_ID).sheet1
        records = sheet.get_all_records()
        return records
    except Exception:
        return []

def save_data(data):
    try:
        client = get_gspread_client()
        sheet = client.open_by_key(SPREADSHEET_ID).sheet1
        sheet.clear()
        rows = [HEADERS]
        for plan in data:
            rows.append([plan.get(h, "") for h in HEADERS])
        sheet.update(values=rows, range_name="A1")
    except Exception as e:
        st.error("⚠️ データの保存に失敗しました。")

if "plans" not in st.session_state:
    st.session_state.plans = load_data()

# --- UIレイアウト ---
query_params = st.query_params
selected_plan_id = query_params.get("plan_id")

st.markdown('<h1 class="title-disney">Dream Park Planner</h1>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; color: #001540; font-weight: bold; margin-bottom: 2rem;">✨ 最高の1日をプロデュースしよう ✨</p>', unsafe_allow_html=True)

if selected_plan_id:
    selected_plan = next((p for p in st.session_state.plans if str(p["id"]) == selected_plan_id), None)
    if selected_plan:
        st.markdown(f"""
            <div style="background: white; border-radius: 20px; padding: 20px; border-left: 10px solid #D4AF37; margin-bottom: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.1); color: #001540;">
                <h2 style="margin:0; color: #001540 !important;">✨ {selected_plan['title']}</h2>
                <p style="color:#001540 !important; font-weight: bold; font-size:1.1rem; margin-top:5px;">🕒 {selected_plan['start']} 〜 {selected_plan['end']} ({selected_plan['duration']}分)</p>
                <div style="display: flex; gap: 20px; margin-top:10px;">
                    <span style="background:#f0f2f5; padding:5px 15px; border-radius:15px; font-size:0.9rem; color: #001540 !important; font-weight: bold;">📍 {selected_plan['location']}</span>
                    <span style="background:#f0f2f5; padding:5px 15px; border-radius:15px; font-size:0.9rem; color: #001540 !important; font-weight: bold;">🎫 {selected_plan['category']}</span>
                </div>
                <hr style="border:none; border-top: 1px dashed #ddd; margin: 15px 0;">
                <p style="white-space: pre-wrap; font-size:1rem; color: #001540 !important;">{selected_plan['memo'] if selected_plan['memo'] else 'メモはありません'}</p>
            </div>
        """, unsafe_allow_html=True)
        if st.button("❌ 詳細を閉じる"):
            st.query_params.clear()
            st.rerun()

col_main, col_form = st.columns([2, 1])

with col_form:
    st.markdown("### 🪄 予定を追加")
    with st.form("add_plan_form", clear_on_submit=True):
        title = st.text_input("タイトル", placeholder="例: ミッキーのマジカルミュージックワールド")
        category = st.selectbox("カテゴリー", CATEGORIES)
        
        c1, c2 = st.columns(2)
        with c1:
            start_time_str = st.text_input("開始時刻", value="09:00", placeholder="例: 0930")
        with c2:
            duration = st.number_input("所要時間 (分)", min_value=1, step=1, value=30)
            
        location = st.text_input("場所", placeholder="例: ファンタジーランド")
        memo = st.text_area("メモ", placeholder="自由に入力してください")
        
        submitted = st.form_submit_button("＋ プランに魔法をかける")
        
        if submitted and title:
            try:
                time_clean = start_time_str.replace(":", "").strip()
                if len(time_clean) == 3: time_clean = "0" + time_clean
                parsed_time = datetime.strptime(time_clean, "%H%M").time()
                start_dt = datetime.combine(datetime.today(), parsed_time)
                end_dt = start_dt + timedelta(minutes=duration)
                
                new_plan = {
                    "id": int(datetime.now().timestamp() * 1000),
                    "title": title, "category": category,
                    "start": start_dt.strftime("%H:%M"), "end": end_dt.strftime("%H:%M"),
                    "duration": duration, "location": location, "memo": memo
                }
                st.session_state.plans.append(new_plan)
                save_data(st.session_state.plans)
                st.balloons()
                st.rerun()
            except ValueError:
                st.error("⚠️ 時刻は「09:30」または「0930」のように半角数字で入力してください！")

with col_main:
    st.markdown("### 🏰 今日のタイムスケジュール")
    if st.session_state.plans:
        px_per_min = 4.0
        start_hour = 9
        end_hour = 22
        container_height = (end_hour - start_hour) * 60 * px_per_min

        html = f'''
        <div style="position: relative; height: 600px; background-color: #ffffff; border-radius: 20px; border: 3px solid #001540; overflow-y: scroll; padding-top: 20px; font-family: 'Noto Sans JP', sans-serif;">
            <div style="height: {container_height}px; position: relative;">
        '''
        for hour in range(start_hour, end_hour + 1):
            top_px = (hour - start_hour) * 60 * px_per_min
            html += f'<div style="position: absolute; top: {top_px}px; left: 10px; font-size: 14px; color: #001540; transform: translateY(-50%); font-weight: bold;">{hour:02d}:00</div>'
            html += f'<div style="position: absolute; top: {top_px}px; left: 65px; right: 0; height: 1px; border-top: 2px dashed #f0e6d2;"></div>'

        for plan in st.session_state.plans:
            sh, sm = map(int, plan["start"].split(":"))
            start_mins = (sh - start_hour) * 60 + sm
            top_px = start_mins * px_per_min
            height_px = plan["duration"] * px_per_min
            style = CATEGORY_STYLE.get(plan["category"], {"color": "#3b82f6", "emoji": "📌"})
            
            html += f"""
            <a href="/?plan_id={plan['id']}" target="_self" style="text-decoration: none;">
                <div style="
                    position: absolute; top: {top_px}px; left: 70px; right: 20px; height: {height_px}px;
                    background-color: #ffffff; color: #001540 !important; border: 1px solid #eaeaea; border-left: 8px solid {style['color']}; 
                    border-radius: 8px; padding: 6px 12px; box-shadow: 0 4px 10px rgba(0,0,0,0.08); overflow: hidden; box-sizing: border-box; z-index: 10; display: flex; flex-direction: column; justify-content: center;
                ">
                    <div style="font-weight: bold; font-size: 15px; margin-bottom: 2px; color: #001540 !important; white-space: nowrap; text-overflow: ellipsis; overflow: hidden;">{style['emoji']} {plan['title']}</div>
                    <div style="font-size: 12px; font-weight: bold; color: #666666 !important;">{plan['start']} - {plan['end']}</div>
                </div>
            </a>
            """
        html += '</div></div>'
        st.markdown(html, unsafe_allow_html=True)
        
        st.markdown("<br><h3 style='color: #001540 !important; font-family: \"Noto Sans JP\", sans-serif; font-weight: bold;'>📋 予定の一覧</h3>", unsafe_allow_html=True)
        for plan in sorted(st.session_state.plans, key=lambda x: x['start']):
            style = CATEGORY_STYLE.get(plan["category"], {"color": "#3b82f6", "emoji": "📌"})
            col_card, col_btn = st.columns([5, 1])
            with col_card:
                st.markdown(f"""
                <div style="background-color: #ffffff; border-radius: 12px; border-left: 6px solid {style['color']}; box-shadow: 0 2px 8px rgba(0,0,0,0.05); padding: 12px 15px; margin-bottom: 8px; display: flex; align-items: center; gap: 15px;">
                    <div style="font-size: 1.2rem; font-weight: bold; color: #001540; min-width: 50px;">{plan['start']}</div>
                    <div style="flex-grow: 1;">
                        <div style="font-size: 1rem; font-weight: bold; color: #001540;">{style['emoji']} {plan['title']}</div>
                        <div style="font-size: 0.85rem; color: #666; margin-top: 2px;">{plan['location'] if plan['location'] else '場所未設定'} ({plan['duration']}分)</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            with col_btn:
                st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)
                if st.button("削除", key=f"del_{plan['id']}", use_container_width=True):
                    st.session_state.plans = [p for p in st.session_state.plans if p['id'] != plan['id']]
                    save_data(st.session_state.plans)
                    st.rerun()
    else:
        st.markdown("<div style='background-color: #e6f3ff; color: #001540; padding: 15px; border-radius: 10px; border-left: 5px solid #6495ED; font-weight: bold;'>ℹ️ 右のフォームから予定を追加してください！</div>", unsafe_allow_html=True)