"""分頁一：探索地圖（羅馬行程主畫面）。"""

from __future__ import annotations

import streamlit as st

from src.components import clean_html, get_scenic_svg
from src.data import ROME_LANDMARKS, TRIP_INFO
from src.state import (
    get_station_progress,
    get_total_points,
    get_unlocked_landmark_ids,
)


def _build_rome_map_svg(unlocked_ids: set[str], selected_id: str) -> str:
    """繪製精緻插畫風羅馬互動地圖（含台伯河、石橋、綠地、路線軌跡與立體徽章/鎖頭）。"""
    ordered = sorted(ROME_LANDMARKS, key=lambda item: item["order"])
    path_pts = " ".join(f"{lm['x']},{lm['y']}" for lm in ordered)
    unlocked_pts = " ".join(f"{lm['x']},{lm['y']}" for lm in ordered[:4])
    future_pts = " ".join(f"{lm['x']},{lm['y']}" for lm in ordered[3:])

    pins_svg: list[str] = []
    for lm in ordered:
        is_unlocked = lm["id"] in unlocked_ids
        is_selected = lm["id"] == selected_id
        x, y = lm["x"], lm["y"]

        halo = (
            f'<circle cx="{x}" cy="{y}" r="22" fill="none" stroke="#C69E4B" stroke-width="2" stroke-dasharray="3 2" opacity="0.95"/>'
            if is_selected
            else ""
        )

        if is_unlocked:
            badge_bg = "#C69E4B" if lm["id"] == "trevi" else "#355E60"
            pin = f"""
            <g filter="url(#pinShadow)">
              {halo}
              <circle cx="{x}" cy="{y}" r="16.5" fill="{badge_bg}" stroke="#FAF7F2" stroke-width="2.4"/>
              <circle cx="{x}" cy="{y}" r="13.5" fill="none" stroke="#DFBC6E" stroke-width="1" opacity="0.8"/>
              <text x="{x}" y="{y + 4.5}" text-anchor="middle" font-size="13">{lm['badge_icon']}</text>
              <circle cx="{x + 12}" cy="{y - 12}" r="6.5" fill="#C69E4B" stroke="#FAF7F2" stroke-width="1.2"/>
              <text x="{x + 12}" y="{y - 9.5}" text-anchor="middle" font-size="7.5" font-weight="700" fill="#FAF7F2">{lm['order']}</text>
            </g>
            """
        else:
            pin = f"""
            <g opacity="0.78">
              {halo}
              <circle cx="{x}" cy="{y}" r="15.5" fill="#E8E2D6" stroke="#8C999A" stroke-width="1.6" stroke-dasharray="3 2"/>
              <text x="{x}" y="{y + 4.5}" text-anchor="middle" font-size="12.5">🔒</text>
              <circle cx="{x + 12}" cy="{y - 12}" r="6.5" fill="#9AA6A7" stroke="#FAF7F2" stroke-width="1.1"/>
              <text x="{x + 12}" y="{y - 9.5}" text-anchor="middle" font-size="7.5" font-weight="700" fill="#FAF7F2">{lm['order']}</text>
            </g>
            """

        label_y = y + 27 if y < 195 else y - 22
        label_bg = "#355E60" if is_selected else ("#FFFDF9" if is_unlocked else "#EFECE5")
        label_fg = "#FAF7F2" if is_selected else ("#2A393B" if is_unlocked else "#6F7C7E")
        label_border = "#C69E4B" if is_selected else "#B6C2C2"
        short_label = lm["name"] if len(lm["name"]) <= 6 else lm["name"][:5] + "…"
        label_w = max(50, len(short_label) * 10 + 12)
        pins_svg.append(
            f"""
            {pin}
            <rect x="{x - label_w / 2}" y="{label_y - 10}" width="{label_w}" height="15" rx="7.5" fill="{label_bg}" stroke="{label_border}" stroke-width="0.9"/>
            <text x="{x}" y="{label_y + 0.5}" text-anchor="middle" font-size="8.2" font-weight="600" fill="{label_fg}">{short_label}</text>
            """
        )

    svg = f"""
    <svg viewBox="0 0 360 248" width="360" height="248" xmlns="http://www.w3.org/2000/svg"
         font-family="'Noto Sans TC','PingFang TC','Microsoft JhengHei','Apple Color Emoji','Segoe UI Emoji',sans-serif">
      <defs>
        <linearGradient id="paperBg" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#FAF6EE"/>
          <stop offset="100%" stop-color="#F2ECE0"/>
        </linearGradient>
        <linearGradient id="tiberGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#96BEC0"/>
          <stop offset="50%" stop-color="#7CA8AA"/>
          <stop offset="100%" stop-color="#699799"/>
        </linearGradient>
        <filter id="pinShadow" x="-30%" y="-30%" width="160%" height="160%">
          <feDropShadow dx="0" dy="2.5" stdDeviation="2.2" flood-color="#243133" flood-opacity="0.22"/>
        </filter>
      </defs>

      <rect width="360" height="248" fill="url(#paperBg)"/>
      <g stroke="#E5DEC9" stroke-width="0.6" opacity="0.65">
        <line x1="0" y1="62" x2="360" y2="62"/>
        <line x1="0" y1="124" x2="360" y2="124"/>
        <line x1="0" y1="186" x2="360" y2="186"/>
        <line x1="90" y1="0" x2="90" y2="248"/>
        <line x1="180" y1="0" x2="180" y2="248"/>
        <line x1="270" y1="0" x2="270" y2="248"/>
      </g>

      <path d="M235 12 Q285 4 336 22 Q352 46 322 58 Q268 62 240 42 Z" fill="#C9D9C8" opacity="0.72"/>
      <path d="M12 132 Q42 122 58 156 Q62 198 30 220 Q8 208 12 132 Z" fill="#CEDCC9" opacity="0.68"/>
      <ellipse cx="318" cy="214" rx="34" ry="22" fill="#CBDAC6" opacity="0.65"/>
      <g fill="#5F8672" opacity="0.78">
        <circle cx="272" cy="30" r="5"/><circle cx="284" cy="26" r="4.5"/><circle cx="310" cy="38" r="5"/>
        <circle cx="30" cy="176" r="5.5"/><circle cx="42" cy="188" r="4"/><circle cx="326" cy="212" r="5"/>
      </g>
      <text x="292" y="49" font-size="7.5" fill="#476B59" font-weight="600">博爾蓋塞綠地</text>

      <g stroke="#E2D9C7" stroke-width="4" fill="none" stroke-linecap="round">
        <path d="M130 35 L265 45 L330 135"/>
        <path d="M140 128 L298 128"/>
        <path d="M174 96 L174 222"/>
      </g>

      <path d="M98 -6 C126 42, 82 88, 108 134 C128 172, 92 212, 114 254"
            fill="none" stroke="url(#tiberGrad)" stroke-width="23" stroke-linecap="round" opacity="0.88"/>
      <path d="M98 -6 C126 42, 82 88, 108 134 C128 172, 92 212, 114 254"
            fill="none" stroke="#E8F2F2" stroke-width="1.4" stroke-dasharray="10 8" opacity="0.7"/>
      <text x="86" y="198" font-size="8" fill="#355E60" font-weight="700" transform="rotate(-72 86 198)">台伯河 Tevere</text>

      <g>
        <rect x="82" y="84" width="33" height="9" rx="2.5" fill="#D5C5AA" stroke="#7A6549" stroke-width="1.1" transform="rotate(-10 98 88)"/>
        <rect x="92" y="144" width="33" height="9" rx="2.5" fill="#D5C5AA" stroke="#7A6549" stroke-width="1.1" transform="rotate(8 108 148)"/>
        <text x="98" y="79" text-anchor="middle" font-size="7" fill="#6E5A3E" font-weight="600">聖天使石橋</text>
      </g>

      <polyline points="{path_pts}" fill="none" stroke="#FAF7F2" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.85"/>
      <polyline points="{unlocked_pts}" fill="none" stroke="#C69E4B" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
      <polyline points="{future_pts}" fill="none" stroke="#4C7C7E" stroke-width="2" stroke-dasharray="4 4" stroke-linecap="round" stroke-linejoin="round" opacity="0.75"/>

      <g transform="translate(332, 224)" opacity="0.75">
        <circle cx="0" cy="0" r="12" fill="#FAF7F2" stroke="#C69E4B" stroke-width="1"/>
        <polygon points="0,-9 2.5,-1 0,-3 -2.5,-1" fill="#355E60"/>
        <polygon points="0,9 2.5,1 0,3 -2.5,1" fill="#C69E4B"/>
        <text x="0" y="-13" text-anchor="middle" font-size="6.5" font-weight="700" fill="#355E60">N</text>
      </g>

      {''.join(pins_svg)}
    </svg>
    """
    return clean_html(svg)


def render_tab_map() -> None:
    """渲染分頁一：探索地圖。"""
    unlocked_ids = get_unlocked_landmark_ids()
    unlocked_cnt, total_cnt, pct = get_station_progress()
    points = get_total_points()

    st.html(
        clean_html(
            f"""
            <div class="ee-card-teal">
              <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;">
                <div>
                  <div style="font-size:10.5px;color:#DFBC6E;font-weight:600;letter-spacing:0.5px;">{TRIP_INFO['day_badge']}</div>
                  <div class="ee-serif" style="font-size:15.5px;font-weight:700;line-height:1.3;margin-top:2px;">{TRIP_INFO['title']}</div>
                </div>
                <div style="background:rgba(250,247,242,0.14);border:1px solid rgba(223,188,110,0.55);border-radius:12px;padding:4px 9px;text-align:right;white-space:nowrap;">
                  <div style="font-size:9px;color:#E8EFEF;">累積積分</div>
                  <div style="font-size:13px;font-weight:700;color:#F7DF9C;">{points:,} pts</div>
                </div>
              </div>
              <div style="margin-top:10px;">
                <div style="display:flex;justify-content:space-between;font-size:11.5px;font-weight:600;">
                  <span>羅馬探索進度</span>
                  <span style="color:#F7DF9C;">已解鎖 {unlocked_cnt} / {total_cnt} 站（{pct}%）</span>
                </div>
                <div class="ee-progress-track" style="background:rgba(250,247,242,0.2);">
                  <div class="ee-progress-fill-gold" style="width:{pct}%;"></div>
                </div>
              </div>
            </div>
            """
        )
    )

    # 使用 st.image 渲染 SVG（以 data URI 圖片形式直接繪製，保留全部漸層與陰影）
    map_svg = _build_rome_map_svg(unlocked_ids, st.session_state.selected_landmark)
    st.image(map_svg, width="stretch")

    st.html(
        '<div style="font-size:11px;color:#6A787A;margin:4px 2px 2px 2px;font-weight:600;">📍 點擊下方景點徽章查看故事與照片縮圖：</div>'
    )
    row1 = st.columns(3)
    row2 = st.columns(3)
    all_cols = row1 + row2
    for col, lm in zip(all_cols, ROME_LANDMARKS):
        with col:
            is_unlocked = lm["id"] in unlocked_ids
            is_selected = st.session_state.selected_landmark == lm["id"]
            icon = lm["badge_icon"] if is_unlocked else "🔒"
            short = lm["name"][:5] if len(lm["name"]) > 5 else lm["name"]
            btn_label = f"{icon} {short}"
            if st.button(
                btn_label,
                key=f"map_pin_{lm['id']}",
                type="primary" if is_selected else "secondary",
                width="stretch",
            ):
                st.session_state.selected_landmark = lm["id"]
                st.rerun()

    selected = next(
        (lm for lm in ROME_LANDMARKS if lm["id"] == st.session_state.selected_landmark),
        ROME_LANDMARKS[0],
    )
    is_sel_unlocked = selected["id"] in unlocked_ids
    status_pill = (
        f'<span class="ee-pill-gold">✨ 已解鎖・{selected["day"]}</span>'
        if is_sel_unlocked
        else f'<span class="ee-pill-muted">🔒 未解鎖・{selected["day"]}</span>'
    )
    thumb_svg = get_scenic_svg(
        selected["scene"],
        locked=not is_sel_unlocked,
        width="86px",
        height="86px",
        uid=f"map_{selected['id']}",
    )

    st.html(
        clean_html(
            f"""
            <div class="ee-card" style="margin-top:4px;">
              <div style="display:flex;gap:11px;align-items:flex-start;">
                <div style="flex-shrink:0;width:86px;height:86px;border-radius:14px;overflow:hidden;border:1.5px solid {'#C69E4B' if is_sel_unlocked else '#D2CEC4'};box-shadow:0 4px 10px rgba(53,94,96,0.1);">
                  {thumb_svg}
                </div>
                <div style="flex:1;min-width:0;">
                  <div style="display:flex;align-items:center;justify-content:space-between;gap:4px;">
                    <div style="font-size:14px;font-weight:700;color:#355E60;">{selected['name']}</div>
                    {status_pill}
                  </div>
                  <div style="font-size:11px;color:#9A7426;font-weight:600;margin-top:2px;">{selected['tagline']}</div>
                  <div style="font-size:11.5px;color:#475456;line-height:1.45;margin-top:5px;">{selected['description']}</div>
                </div>
              </div>
              <div class="ee-journal-divider"></div>
              <div style="display:flex;justify-content:space-between;align-items:center;font-size:11px;">
                <span style="color:#6A787A;">📷 {selected['photo_caption']}</span>
              </div>
              <div style="margin-top:4px;font-size:11px;font-weight:600;color:{'#355E60' if is_sel_unlocked else '#7A8587'};">
                🏅 {selected['reward_text']}
              </div>
            </div>
            """
        )
    )

    st.html(
        clean_html(
            """
            <div class="ee-card-soft" style="padding:11px 14px;border-left:4px solid #C69E4B;">
              <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;">
                <div>
                  <div style="font-size:10px;font-weight:700;color:#9A7426;letter-spacing:0.6px;">✨ 明日旅程搶先預告</div>
                  <div style="font-size:12.5px;font-weight:700;color:#355E60;margin-top:2px;">Day 5 梵蒂岡西斯汀禮拜堂・藝術密碼解鎖</div>
                </div>
                <div style="font-size:20px;">🗝️</div>
              </div>
            </div>
            """
        )
    )
    if st.button("🔥 前往【每日任務】完成 Day 4 許願池打卡", key="jump_to_quests", width="stretch"):
        st.session_state.active_tab = "quests"
        st.rerun()
