"""Streamlit session_state 初始化與跨分頁即時連動邏輯。"""

from __future__ import annotations

import streamlit as st

from src.data import (
    DIY_UPLOAD_COUNTRIES,
    EUROPE_BASE_TRIPS,
    ROME_LANDMARKS,
    TRIP_INFO,
)


def init_session_state() -> None:
    """初始化所有跨分頁共用狀態。"""
    defaults = {
        "active_tab": "map",
        "screenshot_mode": False,
        "phone_height_mode": "fixed",  # "fixed" (844px) | "expanded"
        "unlock_mode": "before",  # "before" | "after"
        "final_days_unlocked": False,  # Day 5-6 全完團預覽
        "trevi_unlocked": False,
        "trevi_media_menu_open": False,
        "trevi_media_mode": None,  # None | "camera" | "video" | "album"
        "trevi_media_bytes": None,
        "trevi_media_kind": None,  # None | "image" | "video"
        "selected_landmark": "trevi",
        "show_trevi_celebration": False,
        "show_physical_puzzle_modal": False,
        "show_share_card_modal": False,
        "physical_order_submitted": False,
        "selected_history_trip_id": "trip_2023_at_cz",
        "selected_locked_region": "nordic",
        "diy_uploads": [],
        "diy_media_menu_open": False,
        "diy_media_mode": "album",  # "camera" | "video" | "album"
        "diy_toast_message": "",
        "redeemed_channel": None,  # None | "travel_credit" | "line_points"
        "points_spent": 0,
        # 帳號與設定分頁狀態
        "is_logged_in": True,
        "login_provider": "LINE 官方帳號快速登入",
        "user_name": "林雅婷",
        "user_tier": "尊榮金卡旅人",
        "user_email": "yating.lin@example.com",
        "user_phone": "0912-345-678",
        "shipping_address": "台北市中山區松江路 123 號 8 樓",
        "notify_quests": True,
        "notify_coupons": True,
        "auto_sync_album": True,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def set_unlock_mode(mode: str) -> None:
    """切換『解鎖前／解鎖後』全局演示狀態，即時連動所有分頁。"""
    st.session_state.unlock_mode = mode
    if mode == "before":
        st.session_state.trevi_unlocked = False
        st.session_state.final_days_unlocked = False
        st.session_state.show_trevi_celebration = False
    elif mode == "after":
        st.session_state.trevi_unlocked = True
        st.session_state.show_trevi_celebration = False


def unlock_trevi_quest(media_bytes: bytes | None = None, media_kind: str | None = None) -> None:
    """完成許願池拍照打卡任務並觸發慶祝彈窗。"""
    st.session_state.trevi_unlocked = True
    st.session_state.unlock_mode = "after"
    st.session_state.show_trevi_celebration = True
    st.session_state.trevi_media_menu_open = False
    if media_bytes is not None:
        st.session_state.trevi_media_bytes = media_bytes
        st.session_state.trevi_media_kind = media_kind


def reset_demo_state() -> None:
    """重設為初始預設演示狀態（4/6 站、14/15 張拼圖）。"""
    st.session_state.unlock_mode = "before"
    st.session_state.trevi_unlocked = False
    st.session_state.trevi_media_menu_open = False
    st.session_state.trevi_media_mode = None
    st.session_state.trevi_media_bytes = None
    st.session_state.trevi_media_kind = None
    st.session_state.final_days_unlocked = False
    st.session_state.show_trevi_celebration = False
    st.session_state.show_physical_puzzle_modal = False
    st.session_state.show_share_card_modal = False
    st.session_state.physical_order_submitted = False
    st.session_state.diy_uploads = []
    st.session_state.diy_media_menu_open = False
    st.session_state.diy_media_mode = "album"
    st.session_state.diy_toast_message = ""
    st.session_state.redeemed_channel = None
    st.session_state.points_spent = 0
    st.session_state.is_logged_in = True


def get_unlocked_landmark_ids() -> set[str]:
    """回傳目前已解鎖的羅馬景點 ID 集合。"""
    unlocked = {lm["id"] for lm in ROME_LANDMARKS if lm["default_unlocked"]}
    if st.session_state.final_days_unlocked:
        unlocked.update({"underground", "palace"})
    return unlocked


def get_station_progress() -> tuple[int, int, int]:
    """回傳 (已解鎖站數, 總站數, 百分比)。"""
    unlocked_count = len(get_unlocked_landmark_ids())
    total = TRIP_INFO["total_stations"]
    pct = round(unlocked_count / total * 100)
    return unlocked_count, total, pct


def get_total_points() -> int:
    """計算當前累積積分（即時反映打卡解鎖與積分兌換）。"""
    pts = TRIP_INFO["base_points"]
    if st.session_state.trevi_unlocked:
        pts += 150
    if st.session_state.final_days_unlocked:
        pts += 450
    pts -= st.session_state.points_spent
    return max(0, pts)


def get_total_puzzle_count() -> int:
    """計算跨旅程累計拼圖張數（預設 14，許願池打卡後 +1 達 15，加上自由行補登與完團）。"""
    count = TRIP_INFO["base_puzzle_count"]
    if st.session_state.trevi_unlocked:
        count += 1
    if st.session_state.final_days_unlocked:
        count += 2
    count += len(st.session_state.diy_uploads)
    return count


def get_puzzle_pieces_unlocked_count() -> int:
    """計算本趟 3x3 羅馬拼圖已亮起塊數（6 -> 7 -> 9）。"""
    if st.session_state.final_days_unlocked:
        return 9
    if st.session_state.trevi_unlocked:
        return 7
    return 6


def add_diy_upload(
    country_label: str,
    year: str,
    note: str,
    has_photo: bool,
    media_bytes: bytes | None = None,
    media_kind: str | None = None,
) -> dict:
    """新增一筆自由行 / 他團照片補登紀錄（非永信行程：點亮地圖＋累計拼圖，無優惠券）。"""
    country_meta = next(
        (c for c in DIY_UPLOAD_COUNTRIES if c["label"] == country_label),
        DIY_UPLOAD_COUNTRIES[0],
    )
    new_idx = len(st.session_state.diy_uploads) + 1
    media_label = "（已附照片）" if media_kind == "image" else ("（已附影片）" if media_kind == "video" else ("（已附照片）" if has_photo else "（旅程紀錄）"))
    entry = {
        "id": f"trip_diy_{new_idx}",
        "year": year,
        "region_key": country_meta["region_key"],
        "region_name": country_meta["city"],
        "title": f"{year} {country_meta['city']}・自由行自主補登",
        "mode": "diy",
        "mode_label": "自由行／他團補登（非永信行程：無單趟優惠券）",
        "color": "#4C7C7E",
        "iso_codes": country_meta["iso_codes"],
        "lat": country_meta["lat"],
        "lon": country_meta["lon"],
        "city": country_meta["city"],
        "badges": [f"📍 {country_meta['city']}旅人足跡章（自主補登）"],
        "landmarks": [f"{country_meta['city']}精選回憶打卡{media_label}"],
        "puzzle_count": 1,
        "puzzle_summary": "成功補登 1 張照片拼圖！已累計入跨旅程集點（本趟不發放永信單趟優惠券）",
        "puzzle_scenes": ["bridge", "coffee"],
        "note": note.strip() or "自主補登旅遊照片，持續點亮個人歐洲探索護照。",
        "media_bytes": media_bytes,
        "media_kind": media_kind,
    }
    st.session_state.diy_uploads.append(entry)
    st.session_state.selected_history_trip_id = entry["id"]
    st.session_state.diy_media_menu_open = False
    st.session_state.diy_toast_message = (
        f"已補登「{country_meta['city']}」為霧藍綠足跡，跨旅程拼圖 +1 張！"
        "（提示：非永信行程無單趟優惠券）"
    )
    return entry


def get_all_europe_trips() -> list[dict]:
    """合併內建歷史旅程與使用者新增的補登旅程。"""
    return list(EUROPE_BASE_TRIPS) + list(st.session_state.diy_uploads)


def get_diy_unlocked_region_keys() -> set[str]:
    """回傳使用者已透過自由行補登點亮的歐洲區域 key。"""
    return {item["region_key"] for item in st.session_state.diy_uploads}
