"""分頁三：我的專屬照片拼圖（3×3 胡桃木框與 5 / 10 / 15 張階梯集點）。"""

from __future__ import annotations

import base64

import streamlit as st

from src.components import clean_html, get_scenic_svg
from src.data import PUZZLE_MILESTONES, PUZZLE_PIECES, TRIP_INFO
from src.state import get_puzzle_pieces_unlocked_count, get_total_puzzle_count


def _image_bytes_to_tag(data: bytes, style: str) -> str:
    b64 = base64.b64encode(data).decode("ascii")
    return f'<img src="data:image/jpeg;base64,{b64}" style="{style}" />'


def _render_walnut_puzzle_grid(unlocked_pieces: int) -> None:
    """繪製 3×3 客製化胡桃木框照片拼圖。"""
    cells_html: list[str] = []
    for piece in PUZZLE_PIECES:
        idx = piece["index"]
        is_lit = idx <= unlocked_pieces
        if idx == 7 and is_lit and st.session_state.get("trevi_media_bytes") and st.session_state.get("trevi_media_kind") == "image":
            svg_tile = _image_bytes_to_tag(
                st.session_state.trevi_media_bytes,
                "width:100%;height:100%;object-fit:cover;display:block;",
            )
        else:
            svg_tile = get_scenic_svg(
                piece["scene"],
                locked=not is_lit,
                width="100%",
                height="100%",
                uid=f"pz_{idx}",
            )

        if is_lit:
            overlay = f"""
            <div style="position:absolute;left:4px;bottom:4px;background:rgba(28,35,37,0.72);color:#FAF7F2;font-size:8.5px;padding:1.5px 5px;border-radius:6px;font-weight:600;">
              {piece['day']}・{piece['title']}
            </div>
            <div style="position:absolute;right:4px;top:4px;width:15px;height:15px;border-radius:50%;background:#C69E4B;color:#FAF7F2;font-size:8.5px;font-weight:700;display:flex;align-items:center;justify-content:center;border:1px solid #FAF7F2;">✓</div>
            """
        elif idx == 7:
            overlay = """
            <div class="ee-puzzle-overlay-text" style="background:rgba(53,94,96,0.72);color:#FAF7F2;">
              <div style="font-size:13px;">⛲</div>
              <div>許願池打卡<br/>解鎖第 15 張</div>
            </div>
            """
        else:
            # 最後 2 塊 (index 8, 9)
            overlay = """
            <div class="ee-puzzle-overlay-text" style="background:rgba(36,49,51,0.72);color:#F7EFE2;">
              <div style="font-size:12px;">🔒</div>
              <div style="font-size:8.5px;line-height:1.25;">完成 Day 5–6 任務<br/>即可解鎖完整拼圖</div>
            </div>
            """

        # 拼圖交接微線增加實體拼圖視覺感
        cells_html.append(
            f"""
            <div class="ee-puzzle-cell" style="border:1px solid rgba(250,247,242,0.45);">
              {svg_tile}
              {overlay}
            </div>
            """
        )

    st.html(
        clean_html(
            f"""
            <div class="ee-walnut-frame">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:7px;padding:0 3px;">
                <span style="font-size:11px;font-weight:700;color:#FBEAC7;letter-spacing:0.4px;">🪵 羅馬金秋・3×3 客製木框拼圖</span>
                <span style="font-size:10.5px;color:#E7D8BE;font-weight:600;">{unlocked_pieces} / 9 塊已點亮</span>
              </div>
              <div class="ee-puzzle-grid">
                {''.join(cells_html)}
              </div>
              <div style="text-align:center;font-size:10px;color:#EADBC2;margin-top:7px;">
                {TRIP_INFO['title']}｜胡桃木典藏邊框
              </div>
            </div>
            """
        )
    )


def _render_milestone_ladder(total_puzzles: int) -> None:
    """顯示 5 / 10 / 15 張跨旅程拼圖階梯集點進度條。"""
    pct = min(100, round(total_puzzles / 15 * 100))
    status_line = (
        "🎉 已集滿 15 張拼圖！免費獲得客製實體拼圖禮盒資格！"
        if total_puzzles >= 15
        else f"再完成 {15 - total_puzzles} 張（前往【每日任務】許願池打卡），即可領取免費實體拼圖禮盒！"
    )

    milestone_rows: list[str] = []
    for ms in PUZZLE_MILESTONES:
        reached = total_puzzles >= ms["target"]
        pill = (
            '<span class="ee-pill-gold">✓ 已達成</span>'
            if reached
            else f'<span class="ee-pill-muted">差 {ms["target"] - total_puzzles} 張</span>'
        )
        row_bg = "background:#FBF4E4;border:1px solid rgba(198,158,75,0.45);" if reached else "background:#F5F2EB;border:1px dashed rgba(106,120,122,0.3);"
        milestone_rows.append(
            f"""
            <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 10px;border-radius:14px;margin-top:6px;{row_bg}">
              <div style="display:flex;align-items:center;gap:8px;">
                <span style="font-size:18px;">{ms['icon']}</span>
                <div>
                  <div style="font-size:11.5px;font-weight:700;color:#355E60;">{ms['title']}：{ms['reward']}</div>
                  <div style="font-size:10px;color:#6A787A;">{ms['detail']}</div>
                </div>
              </div>
              <div style="flex-shrink:0;">{pill}</div>
            </div>
            """
        )

    st.html(
        clean_html(
            f"""
            <div class="ee-card" style="margin-top:10px;">
              <div style="display:flex;justify-content:space-between;align-items:baseline;">
                <div style="font-size:13px;font-weight:700;color:#355E60;">🧩 跨旅程拼圖階梯集點</div>
                <div style="font-size:13px;font-weight:700;color:#C69E4B;">{total_puzzles} / 15 張</div>
              </div>
              <div class="ee-progress-track">
                <div class="ee-progress-fill-teal" style="width:{pct}%;"></div>
              </div>
              <div style="display:flex;justify-content:space-between;font-size:9.5px;color:#6A787A;margin-bottom:4px;">
                <span>0 張</span>
                <span style="color:{'#C69E4B' if total_puzzles>=5 else '#6A787A'};font-weight:600;">5 張明信片</span>
                <span style="color:{'#C69E4B' if total_puzzles>=10 else '#6A787A'};font-weight:600;">10 張胡桃木框</span>
                <span style="color:{'#C69E4B' if total_puzzles>=15 else '#6A787A'};font-weight:700;">15 張實體禮盒</span>
              </div>
              <div style="font-size:11px;color:{'#9A7426' if total_puzzles>=15 else '#355E60'};font-weight:600;background:rgba(76,124,126,0.08);padding:6px 9px;border-radius:10px;margin-top:4px;">
                {status_line}
              </div>
              {''.join(milestone_rows)}
            </div>
            """
        )
    )


def _render_physical_puzzle_modal(total_puzzles: int, unlocked_pieces: int) -> None:
    """實體拼圖禮盒生成預覽彈窗。"""
    eligible = total_puzzles >= 15
    status_msg = (
        "🎁 您已達標 15 張拼圖！尊榮禮盒製作費用：<b>NT$0（旅程結束免費寄送到府）</b>"
        if eligible
        else f"📌 目前累計 {total_puzzles}/15 張，完成 Day 4 許願池打卡即可達標免費寄送門檻！"
    )
    st.html(
        clean_html(
            f"""
            <div class="ee-celebration-box" style="text-align:left;">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <div class="ee-serif" style="font-size:14.5px;font-weight:700;color:#355E60;">🎁 專屬實體拼圖禮盒預覽</div>
                <span class="ee-pill-gold">胡桃木典藏版</span>
              </div>
              <div style="font-size:11.5px;color:#475456;line-height:1.5;margin-top:6px;">
                {status_msg}<br/>
                • 拼圖規格：3×3 義大利進口厚磅卡紙（含胡桃木相框）<br/>
                • 目前收錄：{unlocked_pieces} 塊羅馬金秋風景（完團自動補齊 9 塊）<br/>
                • 寄送資訊：{TRIP_INFO['member_name']}｜預計返國後 7 個工作天寄出
              </div>
            </div>
            """
        )
    )
    c1, c2 = st.columns(2)
    with c1:
        if st.button(
            "✅ 預約返國免費寄送" if not st.session_state.physical_order_submitted else "📦 已完成寄送登記",
            key="confirm_physical_gift",
            type="primary",
            width="stretch",
        ):
            st.session_state.physical_order_submitted = True
            st.rerun()
    with c2:
        if st.button("關閉預覽", key="close_physical_gift", width="stretch"):
            st.session_state.show_physical_puzzle_modal = False
            st.rerun()

    if st.session_state.physical_order_submitted:
        st.success("已登記！旅程結束並補齊所有照片後，永信客服將為您寄出實體拼圖禮盒。")


def _render_share_card_modal(total_puzzles: int, unlocked_pieces: int) -> None:
    """IG / LINE 成就卡預覽彈窗。"""
    st.html(
        clean_html(
            f"""
            <div style="background:linear-gradient(155deg,#355E60 0%,#264547 100%);border:2px solid #C69E4B;border-radius:24px;padding:16px;color:#FAF7F2;box-shadow:0 14px 34px rgba(36,49,51,0.32);margin:8px 0;">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <span style="font-size:10px;letter-spacing:1.2px;color:#F7DF9C;font-weight:700;">EVER EXPRESS｜IG & LINE 成就卡</span>
                <span style="font-size:11px;background:rgba(250,247,242,0.14);padding:2px 8px;border-radius:999px;">2026 羅馬</span>
              </div>
              <div class="ee-serif" style="font-size:17px;font-weight:700;margin-top:8px;color:#FAF7F2;">
                歐洲走一回，回憶永相隨
              </div>
              <div style="font-size:11px;color:#D6E4E4;margin-top:2px;">{TRIP_INFO['member_name']}｜已完成羅馬 {unlocked_pieces}/9 塊拼圖</div>
              <div style="display:flex;gap:8px;margin-top:11px;align-items:center;background:rgba(250,247,242,0.1);padding:10px;border-radius:16px;">
                <div style="width:54px;height:54px;border-radius:10px;overflow:hidden;border:1px solid #C69E4B;flex-shrink:0;">
                  {get_scenic_svg('trevi' if st.session_state.trevi_unlocked else 'colosseum', width='54px', height='54px', uid='share_card')}
                </div>
                <div style="font-size:11px;line-height:1.45;">
                  <div>🏅 已收集徽章：🛡️ ☕ ⛪ {'⛲' if st.session_state.trevi_unlocked else ''}</div>
                  <div>🧩 跨旅程累計：<b style="color:#F7DF9C;">{total_puzzles} 張歐洲拼圖</b></div>
                  <div style="color:#DFECEC;font-size:10px;">「在永恆之城遇見最美好的自己」</div>
                </div>
              </div>
              <div style="display:flex;justify-content:space-between;align-items:center;margin-top:10px;font-size:10px;color:#E8EFEF;">
                <span>📲 掃描加入永信歐洲微包團</span>
                <span style="border:1px solid #C69E4B;padding:2px 7px;border-radius:8px;color:#F7DF9C;">#永信金秋羅馬</span>
              </div>
            </div>
            """
        )
    )
    if st.button("關閉成就卡預覽", key="close_share_card", width="stretch"):
        st.session_state.show_share_card_modal = False
        st.rerun()


def render_tab_puzzle() -> None:
    """渲染分頁三：我的專屬照片拼圖。"""
    total_puzzles = get_total_puzzle_count()
    unlocked_pieces = get_puzzle_pieces_unlocked_count()

    _render_walnut_puzzle_grid(unlocked_pieces)
    _render_milestone_ladder(total_puzzles)

    if st.session_state.show_physical_puzzle_modal:
        _render_physical_puzzle_modal(total_puzzles, unlocked_pieces)

    if st.session_state.show_share_card_modal:
        _render_share_card_modal(total_puzzles, unlocked_pieces)

    # 底部兩顆行動預覽按鈕
    if st.button(
        "🎁 一鍵生成我的專屬實體拼圖（旅程結束免費寄送到府）",
        key="btn_generate_physical",
        type="primary",
        width="stretch",
    ):
        st.session_state.show_physical_puzzle_modal = True
        st.session_state.show_share_card_modal = False
        st.rerun()

    if st.button(
        "📲 分享我的羅馬成就卡到 IG / LINE",
        key="btn_share_ig_line",
        width="stretch",
    ):
        st.session_state.show_share_card_modal = True
        st.session_state.show_physical_puzzle_modal = False
        st.rerun()
