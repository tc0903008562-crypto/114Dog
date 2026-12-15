"""全域 CSS 樣式：莫蘭迪藍綠、暖米白、質感金、旅行手帳卡片與 iPhone 390px 手機外框。"""

from __future__ import annotations

import streamlit as st


def inject_styles(screenshot_mode: bool, phone_height_mode: str) -> None:
    """注入品牌配色、iPhone 直式手機比例容器與截圖模式樣式。"""
    height_css = (
        """
        height: 844px !important;
        max-height: 844px !important;
        overflow-y: auto !important;
        overflow-x: hidden !important;
        scrollbar-width: none !important;
        """
        if phone_height_mode == "fixed"
        else """
        min-height: 844px !important;
        overflow-x: hidden !important;
        """
    )

    screenshot_css = (
        """
        [data-testid="stSidebar"],
        [data-testid="collapsedControl"],
        [data-testid="stSidebarCollapsedControl"],
        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        #MainMenu,
        footer {
            display: none !important;
        }
        [data-testid="stAppViewContainer"] {
            background: radial-gradient(circle at 50% 18%, #F4EFE6 0%, #E7E0D3 100%) !important;
        }
        """
        if screenshot_mode
        else """
        [data-testid="stHeader"] {
            background: transparent !important;
        }
        [data-testid="stAppViewContainer"] {
            background: radial-gradient(circle at 50% 18%, #F4EFE6 0%, #E7E0D3 100%) !important;
        }
        """
    )

    css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;600;700&family=Noto+Serif+TC:wght@600;700&display=swap');

    :root {{
        --ee-teal-dark: #355E60;
        --ee-teal: #4C7C7E;
        --ee-teal-mist: #E6EFEF;
        --ee-cream: #FAF7F2;
        --ee-card: #FFFDF9;
        --ee-gold: #C69E4B;
        --ee-gold-soft: #FBF4E4;
        --ee-ink: #243133;
        --ee-muted: #6A787A;
        --ee-border: rgba(53, 94, 96, 0.14);
    }}

    html, body, [class*="css"] {{
        font-family: 'Noto Sans TC', 'PingFang TC', 'Microsoft JhengHei', sans-serif !important;
        color: var(--ee-ink);
    }}

    {screenshot_css}

    /* 側邊欄精緻配色 */
    [data-testid="stSidebar"] > div:first-child {{
        background: #F6F1E7 !important;
        border-right: 1px solid rgba(53, 94, 96, 0.15);
    }}

    /* 置中 iPhone 直式手機框 (螢幕內寬約 390px) */
    [data-testid="stMainBlockContainer"],
    .main .block-container {{
        max-width: 422px !important;
        width: 100% !important;
        margin: 10px auto 26px auto !important;
        padding: 0 13px 12px 13px !important;
        background: var(--ee-cream) !important;
        border: 11px solid #1C2325 !important;
        border-radius: 48px !important;
        box-shadow:
            0 26px 65px rgba(28, 35, 37, 0.25),
            0 4px 14px rgba(53, 94, 96, 0.12),
            inset 0 0 0 1px rgba(255, 255, 255, 0.6) !important;
        position: relative !important;
        box-sizing: border-box !important;
        {height_css}
    }}

    [data-testid="stMainBlockContainer"]::-webkit-scrollbar,
    .main .block-container::-webkit-scrollbar {{
        display: none !important;
    }}

    /* 消除 Streamlit 預設多餘間距 */
    [data-testid="stMainBlockContainer"] .stElementContainer {{
        margin-bottom: 0.35rem !important;
    }}

    /* 退出純淨截圖模式浮動膠囊（置於手機框外右上角，不影響截圖） */
    div[data-testid="stElementContainer"]:has(.ee-exit-screenshot-anchor) + div[data-testid="stElementContainer"] {{
        position: fixed !important;
        top: 14px !important;
        right: 18px !important;
        width: auto !important;
        z-index: 9999 !important;
    }}
    div[data-testid="stElementContainer"]:has(.ee-exit-screenshot-anchor) + div[data-testid="stElementContainer"] button {{
        background: rgba(53, 94, 96, 0.92) !important;
        color: #FAF7F2 !important;
        border: 1px solid #C69E4B !important;
        border-radius: 999px !important;
        padding: 6px 14px !important;
        font-size: 12px !important;
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.16) !important;
    }}

    /* iPhone 頂部狀態列 */
    .ee-status-bar {{
        position: sticky;
        top: 0;
        z-index: 45;
        background: rgba(250, 247, 242, 0.96);
        backdrop-filter: blur(10px);
        margin: 0 -13px 6px -13px;
        padding: 10px 20px 8px 20px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        border-bottom: 1px solid rgba(53, 94, 96, 0.08);
    }}
    .ee-status-time {{
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 0.3px;
        color: #1C2325;
        width: 48px;
    }}
    .ee-dynamic-island {{
        width: 92px;
        height: 22px;
        background: #141A1C;
        border-radius: 999px;
        display: flex;
        align-items: center;
        justify-content: flex-end;
        padding-right: 7px;
        box-shadow: inset 0 0 0 1px rgba(255,255,255,0.08);
    }}
    .ee-island-cam {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: radial-gradient(circle at 35% 35%, #3B5C68, #0B1012);
    }}
    .ee-status-icons {{
        display: flex;
        align-items: center;
        gap: 5px;
        width: 54px;
        justify-content: flex-end;
    }}

    /* 品牌標頭與旅行手帳卡片 */
    .ee-serif {{
        font-family: 'Noto Serif TC', 'Noto Sans TC', serif !important;
    }}
    .ee-card {{
        background: var(--ee-card);
        border: 1px solid var(--ee-border);
        border-radius: 22px;
        padding: 14px 15px;
        box-shadow: 0 6px 18px rgba(53, 94, 96, 0.06);
        margin-bottom: 10px;
    }}
    .ee-card-soft {{
        background: linear-gradient(145deg, #FFFDF9 0%, #F4EFE4 100%);
        border: 1px solid rgba(198, 158, 75, 0.32);
        border-radius: 22px;
        padding: 14px 15px;
        box-shadow: 0 6px 18px rgba(198, 158, 75, 0.09);
        margin-bottom: 10px;
    }}
    .ee-card-teal {{
        background: linear-gradient(135deg, #355E60 0%, #4C7C7E 100%);
        color: #FAF7F2;
        border-radius: 22px;
        padding: 14px 16px;
        box-shadow: 0 8px 20px rgba(53, 94, 96, 0.22);
        margin-bottom: 10px;
    }}
    .ee-journal-divider {{
        border-top: 1.5px dashed rgba(53, 94, 96, 0.18);
        margin: 10px 0;
    }}

    /* 標籤膠囊 */
    .ee-pill-gold {{
        display: inline-block;
        background: var(--ee-gold-soft);
        color: #9A7426;
        border: 1px solid rgba(198, 158, 75, 0.45);
        font-size: 11px;
        font-weight: 600;
        padding: 3px 9px;
        border-radius: 999px;
    }}
    .ee-pill-teal {{
        display: inline-block;
        background: var(--ee-teal-mist);
        color: var(--ee-teal-dark);
        border: 1px solid rgba(76, 124, 126, 0.3);
        font-size: 11px;
        font-weight: 600;
        padding: 3px 9px;
        border-radius: 999px;
    }}
    .ee-pill-muted {{
        display: inline-block;
        background: #EFECE5;
        color: #6B7779;
        border: 1px solid rgba(107, 119, 121, 0.25);
        font-size: 11px;
        font-weight: 500;
        padding: 3px 9px;
        border-radius: 999px;
    }}

    /* 進度條 */
    .ee-progress-track {{
        width: 100%;
        height: 9px;
        background: rgba(53, 94, 96, 0.12);
        border-radius: 999px;
        overflow: hidden;
        margin: 6px 0;
    }}
    .ee-progress-fill-teal {{
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #4C7C7E 0%, #355E60 65%, #C69E4B 100%);
        transition: width 0.35s ease;
    }}
    .ee-progress-fill-gold {{
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #C69E4B 0%, #DFBC6E 100%);
        transition: width 0.35s ease;
    }}

    /* 全域 Streamlit 按鈕質感優化 */
    [data-testid="stMainBlockContainer"] .stButton > button {{
        border-radius: 14px !important;
        font-size: 12.5px !important;
        font-weight: 600 !important;
        padding: 0.42rem 0.72rem !important;
        border: 1px solid rgba(53, 94, 96, 0.22) !important;
        background: #FFFDF9 !important;
        color: #355E60 !important;
        box-shadow: 0 2px 6px rgba(53, 94, 96, 0.06) !important;
        transition: all 0.18s ease !important;
        min-height: 36px !important;
    }}
    [data-testid="stMainBlockContainer"] .stButton > button:hover,
    [data-testid="stMainBlockContainer"] [data-testid="stDownloadButton"] > button:hover,
    [data-testid="stMainBlockContainer"] [data-testid="stLinkButton"] > a:hover {{
        border-color: #C69E4B !important;
        background: #FBF6EA !important;
        color: #2A4B4D !important;
        transform: translateY(-1px);
    }}
    [data-testid="stMainBlockContainer"] .stButton > button[kind="primary"],
    [data-testid="stMainBlockContainer"] [data-testid="stDownloadButton"] > button[kind="primary"],
    [data-testid="stMainBlockContainer"] [data-testid="stLinkButton"] > a[kind="primary"] {{
        background: linear-gradient(135deg, #355E60 0%, #4C7C7E 100%) !important;
        color: #FAF7F2 !important;
        border: 1px solid #C69E4B !important;
        box-shadow: 0 6px 14px rgba(53, 94, 96, 0.24) !important;
    }}
    [data-testid="stMainBlockContainer"] .stButton > button[kind="primary"]:hover,
    [data-testid="stMainBlockContainer"] [data-testid="stDownloadButton"] > button[kind="primary"]:hover,
    [data-testid="stMainBlockContainer"] [data-testid="stLinkButton"] > a[kind="primary"]:hover {{
        background: linear-gradient(135deg, #2B4E50 0%, #3E6C6E 100%) !important;
        color: #FFFFFF !important;
    }}
    [data-testid="stMainBlockContainer"] [data-testid="stDownloadButton"] > button,
    [data-testid="stMainBlockContainer"] [data-testid="stLinkButton"] > a {{
        border-radius: 14px !important;
        font-size: 12.5px !important;
        font-weight: 600 !important;
        min-height: 38px !important;
        border: 1px solid rgba(53, 94, 96, 0.22) !important;
        background: #FFFDF9 !important;
        color: #355E60 !important;
        box-shadow: 0 2px 6px rgba(53, 94, 96, 0.06) !important;
        text-decoration: none !important;
    }}

    /* 底部 5 分頁導覽列 (Sticky Bottom Dock via st.container(key="ee_bottom_dock")) */
    [data-testid="stMainBlockContainer"] .st-key-ee_bottom_dock {{
        position: sticky !important;
        bottom: 0 !important;
        z-index: 45 !important;
        width: calc(100% + 26px) !important;
        max-width: none !important;
        box-sizing: border-box !important;
        background: rgba(250, 247, 242, 0.97) !important;
        backdrop-filter: blur(12px) !important;
        border-top: 1px solid rgba(53, 94, 96, 0.14) !important;
        margin: 12px -13px -12px -13px !important;
        padding: 8px 12px 10px 12px !important;
        border-radius: 0 0 36px 36px !important;
        box-shadow: 0 -6px 20px rgba(53, 94, 96, 0.08) !important;
    }}
    [data-testid="stMainBlockContainer"] .st-key-ee_bottom_dock [data-testid="stHorizontalBlock"] {{
        display: grid !important;
        grid-template-columns: repeat(5, minmax(0, 1fr)) !important;
        gap: 4px !important;
        width: 100% !important;
    }}
    [data-testid="stMainBlockContainer"] .st-key-ee_bottom_dock [data-testid="stColumn"] {{
        min-width: 0 !important;
        width: 100% !important;
        padding: 0 !important;
    }}
    [data-testid="stMainBlockContainer"] .st-key-ee_bottom_dock .stButton > button,
    [data-testid="stMainBlockContainer"] .st-key-ee_bottom_dock button[data-testid^="stBaseButton"] {{
        width: 100% !important;
        min-width: 0 !important;
        padding: 5px 2px !important;
        border-radius: 13px !important;
        min-height: 46px !important;
        border: 1px solid transparent !important;
        background: transparent !important;
        box-shadow: none !important;
        color: #6E7B7D !important;
    }}
    [data-testid="stMainBlockContainer"] .st-key-ee_bottom_dock .stButton > button:hover,
    [data-testid="stMainBlockContainer"] .st-key-ee_bottom_dock button[data-testid^="stBaseButton"]:hover {{
        background: #F3EFE6 !important;
        border-color: rgba(198, 158, 75, 0.35) !important;
        color: #355E60 !important;
        transform: none !important;
    }}
    [data-testid="stMainBlockContainer"] .st-key-ee_bottom_dock .stButton > button[kind="primary"],
    [data-testid="stMainBlockContainer"] .st-key-ee_bottom_dock button[data-testid="stBaseButton-primary"] {{
        background: #E6EFEF !important;
        color: #355E60 !important;
        border: 1px solid rgba(198, 158, 75, 0.7) !important;
        box-shadow: 0 3px 10px rgba(53, 94, 96, 0.12) !important;
    }}
    [data-testid="stMainBlockContainer"] .st-key-ee_bottom_dock .stButton > button div,
    [data-testid="stMainBlockContainer"] .st-key-ee_bottom_dock .stButton > button p {{
        font-size: 10.5px !important;
        font-weight: 600 !important;
        line-height: 1.25 !important;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: unset !important;
        margin: 0 !important;
        padding: 0 !important;
        text-align: center !important;
    }}

    /* iPhone Home Indicator */
    .ee-home-indicator {{
        width: 118px;
        height: 4px;
        border-radius: 999px;
        background: rgba(28, 35, 37, 0.25);
        margin: 6px auto 0 auto;
        pointer-events: none;
    }}

    /* 胡桃木拼圖外框 */
    .ee-walnut-frame {{
        background: linear-gradient(135deg, #6E4A2E 0%, #52341E 45%, #7A5435 100%);
        padding: 11px;
        border-radius: 22px;
        box-shadow:
            inset 0 2px 4px rgba(255, 224, 180, 0.25),
            inset 0 -3px 6px rgba(24, 12, 4, 0.45),
            0 10px 24px rgba(62, 38, 18, 0.28);
        border: 1.5px solid #9D7149;
    }}
    .ee-puzzle-grid {{
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 3px;
        background: #422917;
        padding: 3px;
        border-radius: 12px;
    }}
    .ee-puzzle-cell {{
        position: relative;
        aspect-ratio: 1 / 1;
        border-radius: 7px;
        overflow: hidden;
        background: #EFE9DD;
    }}
    .ee-puzzle-overlay-text {{
        position: absolute;
        inset: 0;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        padding: 4px;
        font-size: 9.5px;
        line-height: 1.25;
        font-weight: 600;
    }}

    /* 慶祝彈窗卡片（手機內覆蓋式手帳賀卡） */
    .ee-celebration-box {{
        background: linear-gradient(160deg, #FFFDF9 0%, #FDF4DF 100%);
        border: 2px solid #C69E4B;
        border-radius: 24px;
        padding: 16px 15px;
        box-shadow: 0 14px 36px rgba(198, 158, 75, 0.28);
        text-align: center;
        margin: 8px 0 12px 0;
        position: relative;
    }}

    /* 緊湊欄間距 */
    [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"] {{
        gap: 6px !important;
    }}

    /* Plotly 與地圖圖片圓角容器 */
    [data-testid="stPlotlyChart"] {{
        border-radius: 18px;
        overflow: hidden;
        border: 1px solid rgba(53, 94, 96, 0.14);
        background: #FAF7F2;
    }}
    [data-testid="stMainBlockContainer"] [data-testid="stImage"] img {{
        border-radius: 18px !important;
        border: 1px solid rgba(53, 94, 96, 0.16) !important;
        box-shadow: 0 4px 12px rgba(53, 94, 96, 0.08) !important;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
