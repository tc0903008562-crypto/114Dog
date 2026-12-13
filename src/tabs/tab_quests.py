"""分頁二：每日任務挑戰（雙軌認證機制＋拍照／錄影／相簿點開選單）。"""

from __future__ import annotations

import streamlit as st

from src.components import clean_html, render_media_picker
from src.data import DAILY_QUESTS
from src.state import get_total_points, get_total_puzzle_count, unlock_trevi_quest


def _render_celebration_modal(puzzle_count: int) -> None:
    """顯示許願池打卡成功的手機內慶祝彈窗。"""
    st.html(
        clean_html(
            f"""
            <div class="ee-celebration-box">
              <div style="font-size:28px;line-height:1;">🎉✨⛲✨🎉</div>
              <div class="ee-serif" style="font-size:15.5px;font-weight:700;color:#355E60;margin-top:6px;">
                恭喜解鎖新拼圖碎片！
              </div>
              <div style="font-size:12.5px;color:#475456;line-height:1.55;margin-top:6px;">
                獲得 <b style="color:#9A7426;">許願女神徽章</b> ＋ <b style="color:#355E60;">永信優惠券 NT$1,000</b>，<br/>
                且累計達 <b style="color:#C69E4B;font-size:13.5px;">第 {puzzle_count} 張拼圖</b>！
              </div>
              <div style="display:flex;justify-content:center;gap:6px;flex-wrap:wrap;margin-top:10px;">
                <span class="ee-pill-gold">⛲ 許願女神徽章</span>
                <span class="ee-pill-teal">🎟️ 永信優惠券入帳</span>
                <span class="ee-pill-gold">🎁 第15張免費實體拼圖達標</span>
              </div>
            </div>
            """
        )
    )
    media_bytes = st.session_state.get("trevi_media_bytes")
    media_kind = st.session_state.get("trevi_media_kind")
    if media_bytes:
        if media_kind == "video":
            st.video(media_bytes)
        else:
            st.image(media_bytes, caption="您上傳的許願池認證回憶", width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("🧩 前往查看拼圖禮盒", key="modal_go_puzzle", type="primary", width="stretch"):
            st.session_state.show_trevi_celebration = False
            st.session_state.active_tab = "puzzle"
            st.rerun()
    with c2:
        if st.button("✨ 收下獎勵繼續逛", key="modal_close_trevi", width="stretch"):
            st.session_state.show_trevi_celebration = False
            st.rerun()


def _render_quest_card(quest: dict, effective_status: str) -> None:
    """繪製單張任務手帳卡片。"""
    if effective_status == "completed":
        badge_pill = f'<span class="ee-pill-gold">{quest["badge_icon"]} {quest["badge"]}</span>'
        pts_text = f'<span style="font-size:11px;font-weight:700;color:#355E60;">＋{quest["points"]} 積分</span>'
        border_accent = "border-left: 4px solid #C69E4B;"
        extra_note = f'<div style="font-size:11px;color:#355E60;margin-top:5px;">🎟️ {quest["coupon"]}</div>'
    elif effective_status == "active":
        badge_pill = '<span class="ee-pill-teal">🔥 今日焦點任務</span>'
        pts_text = f'<span style="font-size:11px;font-weight:700;color:#C69E4B;">獎勵 {quest["points"]} 積分＋優惠券</span>'
        border_accent = "border: 1.5px solid #C69E4B; background: linear-gradient(155deg,#FFFDF9 0%,#FDF6E6 100%);"
        extra_note = f'<div style="font-size:11px;color:#9A7426;margin-top:5px;">🎁 完成可得：{quest["badge_icon"]} {quest["badge"]} ＋ {quest["coupon"]}</div>'
    else:
        badge_pill = '<span class="ee-pill-muted">🔒 依行程日解鎖</span>'
        pts_text = f'<span style="font-size:11px;color:#7D898B;">預計 ＋{quest["points"]} 積分</span>'
        border_accent = "opacity: 0.76; border-style: dashed;"
        extra_note = f'<div style="font-size:11px;color:#6A787A;margin-top:5px;">✨ 解鎖獎勵：{quest["badge_icon"]} {quest["badge"]}</div>'

    st.html(
        clean_html(
            f"""
            <div class="ee-card" style="{border_accent}">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
                <span style="font-size:10.5px;font-weight:700;color:#4C7C7E;">{quest['day']}｜{quest['location']}</span>
                {badge_pill}
              </div>
              <div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:4px;">
                <div style="font-size:14px;font-weight:700;color:#243133;">{quest['title']}</div>
                {pts_text}
              </div>
              <div style="font-size:11.5px;color:#4C5A5C;line-height:1.45;margin-top:4px;">{quest['summary']}</div>
              {extra_note}
            </div>
            """
        )
    )


def render_tab_quests() -> None:
    """渲染分頁二：每日任務挑戰。"""
    points = get_total_points()
    puzzle_count = get_total_puzzle_count()

    st.html(
        clean_html(
            f"""
            <div class="ee-card-teal">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <span class="ee-pill-gold" style="background:rgba(250,247,242,0.92);">🏅 雙軌認證・官方參團模式</span>
                <span style="font-size:11px;color:#F7DF9C;font-weight:700;">目前 {points:,} 積分</span>
              </div>
              <div style="font-size:13px;font-weight:700;line-height:1.45;margin-top:7px;">
                本趟為永信官方參團：拍照打卡可獲得永信優惠券＋積分
              </div>
              <div style="font-size:10.5px;color:#DFECEC;margin-top:4px;">
                官方導覽與地標 GPS 雙重認證，每張拼圖皆可累積跨旅程實體禮盒進度（目前 {puzzle_count} / 15 張）
              </div>
            </div>
            """
        )
    )

    if st.session_state.show_trevi_celebration:
        _render_celebration_modal(puzzle_count)

    completed_list = []
    active_list = []
    locked_list = []

    for q in DAILY_QUESTS:
        if q["id"] == "q_trevi":
            eff = "completed" if st.session_state.trevi_unlocked else "active"
        elif q["id"] in ("q_sistine", "q_palace"):
            eff = "completed" if st.session_state.final_days_unlocked else "locked"
        else:
            eff = q["status"]

        if eff == "completed":
            completed_list.append((q, eff))
        elif eff == "active":
            active_list.append((q, eff))
        else:
            locked_list.append((q, eff))

    if active_list:
        st.html(
            '<div style="font-size:12.5px;font-weight:700;color:#9A7426;margin:6px 2px 4px 2px;">🔥 進行中任務（今日重點挑戰）</div>'
        )
        for q, eff in active_list:
            _render_quest_card(q, eff)

            # 點開選單：拍照 / 錄影 / 從相簿選擇
            media_bytes, media_kind, _ = render_media_picker("trevi", "許願池打卡認證")
            if media_bytes is not None:
                if st.button(
                    "✨ 使用此照片／影片立即打卡解鎖！",
                    key="btn_trevi_confirm_media",
                    type="primary",
                    width="stretch",
                ):
                    unlock_trevi_quest(media_bytes=media_bytes, media_kind=media_kind)
                    st.rerun()

            if st.button(
                "📸 立即拍照打卡解鎖",
                key="btn_trevi_checkin",
                type="primary",
                width="stretch",
            ):
                unlock_trevi_quest()
                st.rerun()

    st.html(
        f'<div style="font-size:12.5px;font-weight:700;color:#355E60;margin:10px 2px 4px 2px;">✅ 已完成（{len(completed_list)} 項）</div>'
    )
    for q, eff in completed_list:
        _render_quest_card(q, eff)

    if locked_list:
        st.html(
            f'<div style="font-size:12.5px;font-weight:700;color:#6A787A;margin:10px 2px 4px 2px;">🔒 待解鎖（{len(locked_list)} 項）</div>'
        )
        for q, eff in locked_list:
            _render_quest_card(q, eff)
