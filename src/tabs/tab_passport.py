"""分頁四：全歐洲互動護照與回購禮遇（開放式防卸載設計）。"""

from __future__ import annotations

import math

import plotly.graph_objects as go
import streamlit as st

from src.components import clean_html, get_scenic_svg, render_media_picker
from src.data import DIY_UPLOAD_COUNTRIES, LOCKED_EUROPE_REGIONS
from src.state import (
    add_diy_upload,
    get_all_europe_trips,
    get_diy_unlocked_region_keys,
    get_total_points,
)


def _curved_geo_arc(
    lat1: float, lon1: float, lat2: float, lon2: float, arc_lift: float = 1.6, steps: int = 24
) -> tuple[list[float], list[float]]:
    """產生兩點間的平滑弧線經緯度座標，用於跨年航線軌跡。"""
    lats: list[float] = []
    lons: list[float] = []
    for i in range(steps + 1):
        t = i / steps
        lat = lat1 + (lat2 - lat1) * t + math.sin(math.pi * t) * arc_lift
        lon = lon1 + (lon2 - lon1) * t
        lats.append(lat)
        lons.append(lon)
    return lats, lons


def _build_europe_passport_figure(trips: list[dict], diy_keys: set[str], selected_locked_key: str) -> go.Figure:
    """使用 Plotly 真實歐洲地理輪廓建立雙軌點亮地圖與跨年航線軌跡。"""
    iso_to_status: dict[str, tuple[int, str, str]] = {}

    # 1) 未解鎖目標區域（底層虛線探索區 = code 0）
    for r_key, region in LOCKED_EUROPE_REGIONS.items():
        if r_key in diy_keys:
            continue
        for iso in region["iso_codes"]:
            iso_to_status[iso] = (
                0,
                region["name"],
                f"未解鎖探索區｜推薦：{region['route_title']}",
            )

    # 2) 自由行／自主上傳（霧藍綠色 #4C7C7E = code 1）
    for trip in trips:
        if trip["mode"] == "diy":
            for iso in trip["iso_codes"]:
                iso_to_status[iso] = (
                    1,
                    trip["region_name"],
                    f"{trip['year']} 自由行／補登（霧藍綠足跡・無優惠券）",
                )

    # 3) 永信官方參團（質感金 #C69E4B = code 2）
    for trip in trips:
        if trip["mode"] == "official":
            for iso in trip["iso_codes"]:
                iso_to_status[iso] = (
                    2,
                    trip["region_name"],
                    f"{trip['year']} 永信官方參團（尊榮金色足跡）",
                )

    locations = list(iso_to_status.keys())
    z_vals = [iso_to_status[iso][0] for iso in locations]
    names = [iso_to_status[iso][1] for iso in locations]
    hover_texts = [f"<b>{iso_to_status[iso][1]}</b><br>{iso_to_status[iso][2]}" for iso in locations]

    fig = go.Figure()

    # 真實國家輪廓填色層
    fig.add_trace(
        go.Choropleth(
            locations=locations,
            z=z_vals,
            locationmode="ISO-3",
            text=hover_texts,
            customdata=names,
            hovertemplate="%{text}<extra></extra>",
            colorscale=[
                [0.0, "#E7E1D5"],   # 0: 未解鎖
                [0.33, "#E7E1D5"],
                [0.34, "#4C7C7E"],  # 1: 自由行霧藍綠
                [0.66, "#4C7C7E"],
                [0.67, "#C69E4B"],  # 2: 永信參團金色
                [1.0, "#C69E4B"],
            ],
            zmin=0,
            zmax=2,
            showscale=False,
            marker_line_color="#FAF7F2",
            marker_line_width=1.0,
        )
    )

    # 未解鎖區域虛線航線（從 2026 義大利羅馬向外延伸虛線）
    for r_key, region in LOCKED_EUROPE_REGIONS.items():
        if r_key in diy_keys:
            continue
        is_sel = r_key == selected_locked_key
        arc_lat, arc_lon = _curved_geo_arc(41.9, 12.5, region["lat"], region["lon"], arc_lift=1.8)
        fig.add_trace(
            go.Scattergeo(
                lat=arc_lat,
                lon=arc_lon,
                mode="lines",
                line=dict(
                    width=2.0 if is_sel else 1.2,
                    color="#355E60" if is_sel else "#8C9899",
                    dash="dot",
                ),
                hoverinfo="skip",
                showlegend=False,
            )
        )
        fig.add_trace(
            go.Scattergeo(
                lat=[region["lat"]],
                lon=[region["lon"]],
                mode="markers+text",
                marker=dict(
                    size=16 if is_sel else 12,
                    color="#FAF7F2" if is_sel else "rgba(250,247,242,0.85)",
                    line=dict(width=1.8 if is_sel else 1.2, color="#355E60" if is_sel else "#7D8A8C"),
                ),
                text=[f"🔒{region['short_name']}"],
                textposition="bottom center",
                textfont=dict(size=9.5, color="#355E60" if is_sel else "#5C686A"),
                customdata=[r_key],
                hovertemplate=f"<b>{region['name']}</b><br>點擊推薦：{region['route_title']}<extra></extra>",
                showlegend=False,
            )
        )

    # 跨年已點亮旅程航線軌跡（2023 奧捷 -> 2024 法國 -> 2025 瑞士 -> 2026 義大利 + 新增補登）
    sorted_trips = sorted(trips, key=lambda item: int(item["year"]))
    for i in range(len(sorted_trips) - 1):
        a, b = sorted_trips[i], sorted_trips[i + 1]
        arc_lat, arc_lon = _curved_geo_arc(a["lat"], a["lon"], b["lat"], b["lon"], arc_lift=1.4)
        fig.add_trace(
            go.Scattergeo(
                lat=arc_lat,
                lon=arc_lon,
                mode="lines",
                line=dict(width=2.2, color="#B08432"),
                hoverinfo="skip",
                showlegend=False,
            )
        )

    # 已點亮年份座標點標記
    for trip in sorted_trips:
        is_official = trip["mode"] == "official"
        dot_color = "#C69E4B" if is_official else "#4C7C7E"
        fig.add_trace(
            go.Scattergeo(
                lat=[trip["lat"]],
                lon=[trip["lon"]],
                mode="markers+text",
                marker=dict(
                    size=11,
                    color=dot_color,
                    line=dict(width=2, color="#FAF7F2"),
                ),
                text=[f"{trip['year']}"],
                textposition="top center",
                textfont=dict(size=9.5, color="#243133"),
                customdata=[trip["id"]],
                hovertemplate=f"<b>{trip['title']}</b><br>{trip['mode_label']}<extra></extra>",
                showlegend=False,
            )
        )

    fig.update_geos(
        scope="europe",
        projection_type="natural earth",
        lonaxis_range=[-12, 31],
        lataxis_range=[35, 68],
        showland=True,
        landcolor="#F4EFE6",
        showocean=True,
        oceancolor="#E2ECEC",
        showcountries=True,
        countrycolor="#DCD5C6",
        showcoastlines=True,
        coastlinecolor="#C8C2B4",
        bgcolor="#FAF7F2",
    )
    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=0),
        height=265,
        paper_bgcolor="#FAF7F2",
        dragmode=False,
        clickmode="event+select",
    )
    return fig


def _handle_map_selection(selection_event: object, trips: list[dict]) -> None:
    """根據 Plotly 地圖點擊即時連動未解鎖推薦區或過往歷史紀錄。"""
    if not selection_event or not hasattr(selection_event, "selection"):
        return
    pts = getattr(selection_event.selection, "points", []) or []
    if not pts:
        return
    pt = pts[0]
    custom = pt.get("customdata")
    location_iso = pt.get("location")

    if isinstance(custom, list) and custom:
        custom = custom[0]
    if isinstance(custom, str):
        if custom in LOCKED_EUROPE_REGIONS:
            if st.session_state.selected_locked_region != custom:
                st.session_state.selected_locked_region = custom
                st.rerun()
            return
        if any(t["id"] == custom for t in trips):
            if st.session_state.selected_history_trip_id != custom:
                st.session_state.selected_history_trip_id = custom
                st.rerun()
            return

    if isinstance(location_iso, str):
        for r_key, region in LOCKED_EUROPE_REGIONS.items():
            if location_iso in region["iso_codes"]:
                if st.session_state.selected_locked_region != r_key:
                    st.session_state.selected_locked_region = r_key
                    st.rerun()
                return
        for trip in trips:
            if location_iso in trip["iso_codes"]:
                if st.session_state.selected_history_trip_id != trip["id"]:
                    st.session_state.selected_history_trip_id = trip["id"]
                    st.rerun()
                return


def render_tab_passport() -> None:
    """渲染分頁四：全歐洲互動護照與回購禮遇。"""
    trips = get_all_europe_trips()
    diy_keys = get_diy_unlocked_region_keys()
    points = get_total_points()

    # 頂部護照圖例與地圖
    st.html(
        clean_html(
            """
            <div class="ee-card" style="padding:11px 13px;">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <div class="ee-serif" style="font-size:14.5px;font-weight:700;color:#355E60;">🌍 全歐洲互動護照</div>
                <span class="ee-pill-gold">跨年航線已啟動</span>
              </div>
              <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:6px;font-size:10px;color:#475456;">
                <span><b style="color:#C69E4B;">● 金色</b> 永信參團（23奧捷・25瑞士・26義大利）</span>
                <span><b style="color:#4C7C7E;">● 霧藍綠</b> 自由行補登（24法國巴黎）</span>
                <span><b>◌ 虛線</b> 未解鎖（北歐・英倫・西葡・希臘）</span>
              </div>
            </div>
            """
        )
    )

    fig = _build_europe_passport_figure(trips, diy_keys, st.session_state.selected_locked_region)
    event = st.plotly_chart(
        fig,
        width="stretch",
        on_select="rerun",
        selection_mode="points",
        config={"displayModeBar": False, "scrollZoom": False},
        key="europe_passport_map",
    )
    _handle_map_selection(event, trips)

    # 開放式防卸載機制：＋ 自由行 / 他團照片補登
    with st.expander("＋ 自由行 / 他團照片補登（開放式防卸載）", expanded=False):
        st.html(
            clean_html(
                """
                <div style="background:#E6EFEF;border-left:3.5px solid #4C7C7E;padding:7px 10px;border-radius:10px;font-size:11px;color:#355E60;margin-bottom:8px;">
                  <b>開放式足跡設計：</b>就算下次不是跟永信出團，依然可上傳旅遊照片點亮地圖（霧藍綠色）並累計跨旅程拼圖張數！<br/>
                  <span style="color:#9A7426;font-weight:700;">⚠️ 非永信行程：無單趟優惠券（僅累計拼圖與點亮地圖）</span>
                </div>
                """
            )
        )
        country_labels = [c["label"] for c in DIY_UPLOAD_COUNTRIES]
        sel_country = st.selectbox("選擇歐洲目的地", country_labels, key="diy_country_select")
        sel_year = st.selectbox("旅遊年份", ["2026", "2025", "2024", "2027"], key="diy_year_select")
        media_bytes, media_kind, _ = render_media_picker("diy", "自由行 / 他團補登")
        diy_note = st.text_input("寫一句旅行手帳備忘", placeholder="例如：聖托里尼藍頂教堂夕陽太美了", key="diy_note_input")
        if st.button("📍 立即補登點亮地圖（非永信行程：無單趟優惠券）", key="btn_submit_diy", type="primary", width="stretch"):
            add_diy_upload(
                sel_country,
                sel_year,
                diy_note,
                media_bytes is not None,
                media_bytes=media_bytes,
                media_kind=media_kind,
            )
            st.rerun()

    if st.session_state.diy_toast_message:
        st.info(st.session_state.diy_toast_message)

    # 跨行程里程碑轉換：集滿 3 張地圖獎勵條
    completed_maps = 3 + len(st.session_state.diy_uploads)
    st.html(
        clean_html(
            f"""
            <div class="ee-card-soft" style="border-left:4px solid #C69E4B;">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <div style="font-size:12.5px;font-weight:700;color:#355E60;">🏆 集滿 3 張地圖獎勵條</div>
                <span class="ee-pill-gold">已達標 {completed_maps} / 3 張</span>
              </div>
              <div class="ee-progress-track">
                <div class="ee-progress-fill-gold" style="width:100%;"></div>
              </div>
              <div style="font-size:11px;color:#475456;line-height:1.45;">
                已集滿 3 張完成地圖（<b>2023 奧捷</b>、<b>2024 法國自由行</b>、<b>2025 瑞士</b>）<br/>
                → <b style="color:#9A7426;">已解鎖「第 4 次跟永信出團專屬優惠價」</b>（2026 義大利已享禮遇，下趟續享老友折扣！）
              </div>
            </div>
            """
        )
    )

    # 整合「歷史團旅紀錄時間軸」
    st.markdown(
        '<div style="font-size:12.5px;font-weight:700;color:#355E60;margin:8px 2px 4px 2px;">🕰️ 歷史團旅紀錄時間軸（點擊查看徽章・景點・拼圖）</div>',
        unsafe_allow_html=True,
    )
    timeline_cols = st.columns(2)
    for idx, trip in enumerate(trips):
        col = timeline_cols[idx % 2]
        with col:
            is_sel = st.session_state.selected_history_trip_id == trip["id"]
            dot = "🟡" if trip["mode"] == "official" else "🔵"
            btn_lbl = f"{dot} {trip['year']} {trip['region_name']}"
            if st.button(
                btn_lbl,
                key=f"hist_btn_{trip['id']}",
                type="primary" if is_sel else "secondary",
                width="stretch",
            ):
                st.session_state.selected_history_trip_id = trip["id"]
                st.rerun()

    sel_trip = next(
        (t for t in trips if t["id"] == st.session_state.selected_history_trip_id),
        trips[0],
    )
    pill_cls = "ee-pill-gold" if sel_trip["mode"] == "official" else "ee-pill-teal"
    mini_puzzles = "".join(
        f'<div style="width:42px;height:42px;border-radius:8px;overflow:hidden;border:1px solid #C69E4B;">{get_scenic_svg(sc, width="42px", height="42px", uid=f"hist_{sel_trip["id"]}_{i}")}</div>'
        for i, sc in enumerate(sel_trip["puzzle_scenes"][:4])
    )
    badges_html = " ".join(f'<span class="ee-pill-muted" style="margin:2px 2px 0 0;">{b}</span>' for b in sel_trip["badges"])
    landmarks_text = "・".join(sel_trip["landmarks"])

    st.html(
        clean_html(
            f"""
            <div class="ee-card">
              <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:6px;">
                <div style="font-size:13px;font-weight:700;color:#355E60;">{sel_trip['title']}</div>
                <span class="{pill_cls}" style="flex-shrink:0;">{sel_trip['mode_label']}</span>
              </div>
              <div style="font-size:11px;color:#475456;margin-top:5px;">“{sel_trip['note']}”</div>
              <div style="margin-top:6px;">{badges_html}</div>
              <div style="font-size:11px;color:#355E60;margin-top:6px;">
                <b>📍 解鎖景點：</b>{landmarks_text}
              </div>
              <div class="ee-journal-divider"></div>
              <div style="font-size:10.5px;font-weight:700;color:#9A7426;margin-bottom:5px;">🧩 專屬拼圖縮圖（{sel_trip['puzzle_summary']}）</div>
              <div style="display:flex;gap:6px;align-items:center;">
                {mini_puzzles}
              </div>
            </div>
            """
        )
    )
    if sel_trip.get("media_bytes"):
        if sel_trip.get("media_kind") == "video":
            st.video(sel_trip["media_bytes"])
        else:
            st.image(sel_trip["media_bytes"], caption=f"{sel_trip['city']} 實拍記憶", width="stretch")

    # 連動「回購與下一站推薦」
    st.markdown(
        '<div style="font-size:12.5px;font-weight:700;color:#355E60;margin:8px 2px 4px 2px;">✈️ 點選未解鎖區域，即時連動下一站回購推薦：</div>',
        unsafe_allow_html=True,
    )
    region_keys = list(LOCKED_EUROPE_REGIONS.keys())
    reg_cols = st.columns(4)
    for col, r_key in zip(reg_cols, region_keys):
        region = LOCKED_EUROPE_REGIONS[r_key]
        is_sel = st.session_state.selected_locked_region == r_key
        with col:
            if st.button(
                f"🔒 {region['short_name']}",
                key=f"locked_reg_{r_key}",
                type="primary" if is_sel else "secondary",
                width="stretch",
            ):
                st.session_state.selected_locked_region = r_key
                st.rerun()

    rec = LOCKED_EUROPE_REGIONS[st.session_state.selected_locked_region]
    st.html(
        clean_html(
            f"""
            <div class="ee-card-teal" style="margin-top:4px;">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <span style="font-size:10px;color:#F7DF9C;font-weight:700;letter-spacing:0.5px;">🎯 下一站專屬推薦｜{rec['name']}</span>
                <span class="ee-pill-gold" style="background:rgba(250,247,242,0.92);">{rec['discount']}</span>
              </div>
              <div class="ee-serif" style="font-size:14.5px;font-weight:700;margin-top:5px;">{rec['route_title']}</div>
              <div style="font-size:11px;color:#DFECEC;margin-top:3px;line-height:1.45;">{rec['highlights']}</div>
              <div style="font-size:10.5px;color:#F7DF9C;margin-top:5px;">🏅 預告解鎖：{rec['badge_preview']}｜{rec['season']}</div>
              <div style="background:rgba(250,247,242,0.12);border:1px solid rgba(223,188,110,0.45);border-radius:14px;padding:8px 10px;margin-top:8px;">
                <div style="font-size:11.5px;font-weight:700;color:#FAF7F2;">🎟️ 老友回購優惠 NT$5,000 ＋ 累積積分折抵</div>
                <div style="font-size:10.5px;color:#E6EFEF;margin-top:2px;">目前可用積分：<b>{points:,} pts</b>（{rec['points_redeem']}）</div>
              </div>
            </div>
            """
        )
    )

    # 永信旅遊金 / LINE POINTS 兌換互動
    rc1, rc2 = st.columns(2)
    with rc1:
        if st.button("💳 兌換永信旅遊金 NT$500", key="redeem_travel_credit", width="stretch"):
            if points >= 500:
                st.session_state.points_spent += 500
                st.session_state.redeemed_channel = "已兌換「永信旅遊金 NT$500」至會員帳戶（折抵 500 積分）！"
                st.rerun()
            else:
                st.session_state.redeemed_channel = "目前積分不足 500 pts，完成每日任務即可累積！"
                st.rerun()
    with rc2:
        if st.button("💚 兌換 LINE POINTS 300點", key="redeem_line_points", width="stretch"):
            if points >= 500:
                st.session_state.points_spent += 500
                st.session_state.redeemed_channel = "已兌換「LINE POINTS 300 點」序號（折抵 500 積分）！"
                st.rerun()
            else:
                st.session_state.redeemed_channel = "目前積分不足 500 pts，完成每日任務即可累積！"
                st.rerun()

    if st.session_state.redeemed_channel:
        st.success(st.session_state.redeemed_channel)

    st.link_button(
        "🌐 前往永信旅行社官網看旅遊資訊（ystravel.com.tw）",
        "https://www.ystravel.com.tw/",
        width="stretch",
    )
