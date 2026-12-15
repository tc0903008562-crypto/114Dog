"""永信旅行社（Ever Express）手機版互動 UI 原型主程式。"""

from __future__ import annotations

import streamlit as st

from src.components import (
    render_bottom_tab_bar,
    render_brand_subbar,
    render_iphone_status_bar,
)
from src.state import (
    get_station_progress,
    get_total_points,
    get_total_puzzle_count,
    init_session_state,
    reset_demo_state,
    set_unlock_mode,
)
from src.styles import inject_styles
from src.tabs.tab_account import render_tab_account
from src.tabs.tab_map import render_tab_map
from src.tabs.tab_passport import render_tab_passport
from src.tabs.tab_puzzle import render_tab_puzzle
from src.tabs.tab_quests import render_tab_quests

st.set_page_config(
    page_title="永信旅行社｜歐洲走一回，回憶永相隨",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _render_sidebar() -> None:
    """側邊欄簡報演示控制台（純淨截圖模式下會自動隱藏）。"""
    with st.sidebar:
        st.markdown("### 🧭 永信原型控制台")
        st.caption("歐洲走一回，回憶永相隨｜簡報與互動演示工具")

        screenshot_on = st.toggle(
            "📸 純淨截圖模式（隱藏側邊欄）",
            value=st.session_state.screenshot_mode,
            help="開啟後將隱藏側邊欄與工具列，僅保留置中 390px iPhone 畫面方便簡報截圖。",
        )
        if screenshot_on != st.session_state.screenshot_mode:
            st.session_state.screenshot_mode = screenshot_on
            st.rerun()

        height_label = st.radio(
            "📱 手機視窗高度",
            options=["固定 iPhone 比例 (844px 滾動)", "完整展開 (方便直式長截圖)"],
            index=0 if st.session_state.phone_height_mode == "fixed" else 1,
        )
        new_height_mode = "fixed" if "844px" in height_label else "expanded"
        if new_height_mode != st.session_state.phone_height_mode:
            st.session_state.phone_height_mode = new_height_mode
            st.rerun()

        st.divider()
        st.markdown("#### 🔓 解鎖前／解鎖後狀態切換")
        mode_choice = st.radio(
            "即時連動所有分頁狀態",
            options=["解鎖前（行中預設｜14/15 張）", "解鎖後（許願池打卡｜15/15 達標）"],
            index=0 if st.session_state.unlock_mode == "before" else 1,
        )
        target_mode = "before" if "解鎖前" in mode_choice else "after"
        if target_mode != st.session_state.unlock_mode:
            set_unlock_mode(target_mode)
            st.rerun()

        final_preview = st.checkbox(
            "✨ 預覽 Day 5–6 全站完團解鎖（6/6 站・9/9 拼圖）",
            value=st.session_state.final_days_unlocked,
        )
        if final_preview != st.session_state.final_days_unlocked:
            st.session_state.final_days_unlocked = final_preview
            if final_preview:
                st.session_state.trevi_unlocked = True
                st.session_state.unlock_mode = "after"
            st.rerun()

        st.divider()
        unlocked_cnt, total_cnt, pct = get_station_progress()
        points = get_total_points()
        puzzles = get_total_puzzle_count()
        st.markdown("#### 📊 即時狀態同步")
        st.markdown(
            f"- 羅馬探索進度：**{unlocked_cnt} / {total_cnt} 站（{pct}%）**\n"
            f"- 累積積分：**{points:,} pts**\n"
            f"- 跨旅程拼圖：**{puzzles} / 15 張**\n"
            f"- 許願池打卡：**{'✅ 已完成' if st.session_state.trevi_unlocked else '🔥 進行中'}**"
        )

        if st.button("🔄 重設回初始預設狀態", width="stretch"):
            reset_demo_state()
            st.rerun()


def main() -> None:
    init_session_state()

    if not st.session_state.screenshot_mode:
        _render_sidebar()

    inject_styles(
        screenshot_mode=st.session_state.screenshot_mode,
        phone_height_mode=st.session_state.phone_height_mode,
    )

    # 純淨截圖模式下，在手機外框右上角保留一顆輕巧的還原按鈕
    if st.session_state.screenshot_mode:
        st.markdown('<div class="ee-exit-screenshot-anchor"></div>', unsafe_allow_html=True)
        if st.button("✖ 退出截圖模式", key="btn_exit_screenshot"):
            st.session_state.screenshot_mode = False
            st.rerun()

    # iPhone 390px 手機畫面內容
    render_iphone_status_bar()
    render_brand_subbar(get_total_points())

    active = st.session_state.active_tab
    if active == "map":
        render_tab_map()
    elif active == "quests":
        render_tab_quests()
    elif active == "puzzle":
        render_tab_puzzle()
    elif active == "passport":
        render_tab_passport()
    elif active == "account":
        render_tab_account()

    render_bottom_tab_bar()


if __name__ == "__main__":
    main()
