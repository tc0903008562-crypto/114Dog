"""共用 UI 元件、手繪旅行手帳風格 SVG 插畫庫與多媒體點開選單。"""

from __future__ import annotations

import streamlit as st


def clean_html(raw: str) -> str:
    """移除每行前導空白，避免 Markdown 或 HTML 解析異常。"""
    return "\n".join(line.strip() for line in raw.splitlines() if line.strip())


def render_iphone_status_bar() -> None:
    """繪製 iPhone 頂部狀態列（9:41、動態島、訊號與電量）。"""
    html = clean_html(
        """
        <div class="ee-status-bar">
          <div class="ee-status-time">9:41</div>
          <div class="ee-dynamic-island">
            <div class="ee-island-cam"></div>
          </div>
          <div class="ee-status-icons">
            <svg width="15" height="11" viewBox="0 0 15 11" fill="none" xmlns="http://www.w3.org/2000/svg">
              <rect x="0.5" y="7" width="2.2" height="3.5" rx="0.6" fill="#1C2325"/>
              <rect x="4" y="5" width="2.2" height="5.5" rx="0.6" fill="#1C2325"/>
              <rect x="7.5" y="3" width="2.2" height="7.5" rx="0.6" fill="#1C2325"/>
              <rect x="11" y="0.8" width="2.2" height="9.7" rx="0.6" fill="#1C2325"/>
            </svg>
            <svg width="22" height="11" viewBox="0 0 22 11" fill="none" xmlns="http://www.w3.org/2000/svg">
              <rect x="0.6" y="0.8" width="18.5" height="9.4" rx="2.4" stroke="#1C2325" stroke-width="1.1"/>
              <rect x="2.2" y="2.3" width="14.2" height="6.4" rx="1.3" fill="#355E60"/>
              <path d="M20.2 3.8V7.2C20.9 6.9 21.3 6.3 21.3 5.5C21.3 4.7 20.9 4.1 20.2 3.8Z" fill="#1C2325"/>
            </svg>
          </div>
        </div>
        """
    )
    st.html(html)


def render_brand_subbar(points: int) -> None:
    """顯示永信旅行社品牌微標頭與即時積分膠囊。"""
    html = clean_html(
        f"""
        <div style="display:flex;align-items:center;justify-content:space-between;padding:2px 2px 6px 2px;">
          <div style="display:flex;align-items:center;gap:6px;">
            <span style="display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:8px;background:linear-gradient(135deg,#355E60,#4C7C7E);color:#FAF7F2;font-size:12px;font-weight:700;border:1px solid #C69E4B;">永</span>
            <div>
              <div style="font-size:11.5px;font-weight:700;color:#355E60;line-height:1.1;">永信旅行社 Ever Express</div>
              <div style="font-size:9.5px;color:#6A787A;letter-spacing:0.3px;">歐洲走一回，回憶永相隨</div>
            </div>
          </div>
          <div class="ee-pill-gold">✨ {points:,} 積分</div>
        </div>
        """
    )
    st.html(html)


def render_bottom_tab_bar() -> None:
    """渲染底部 5 個可切換分頁導覽列。"""
    tabs = [
        ("map", "🗺️  \n探索"),
        ("quests", "✨  \n任務"),
        ("puzzle", "🧩  \n拼圖"),
        ("passport", "🌍  \n護照"),
        ("account", "👤  \n帳號"),
    ]
    with st.container(key="ee_bottom_dock"):
        cols = st.columns(5)
        for col, (tab_key, label) in zip(cols, tabs):
            with col:
                is_active = st.session_state.active_tab == tab_key
                if st.button(
                    label,
                    key=f"nav_tab_{tab_key}",
                    type="primary" if is_active else "secondary",
                    width="stretch",
                ):
                    st.session_state.active_tab = tab_key
                    st.rerun()
        st.html('<div class="ee-home-indicator"></div>')


def render_media_picker(prefix: str, context_label: str) -> tuple[bytes | None, str | None, str | None]:
    """渲染手機版『拍照／錄影／從相簿選擇』點開選單，回傳 (檔案位元組, 類型 'image'|'video', 檔名)。"""
    menu_key = f"{prefix}_media_menu_open"
    mode_key = f"{prefix}_media_mode"
    if menu_key not in st.session_state:
        st.session_state[menu_key] = False
    if mode_key not in st.session_state:
        st.session_state[mode_key] = None

    is_open = st.session_state[menu_key]
    trigger_label = "🔽 收合照片／影片選單" if is_open else "📸 拍照 / 錄影 / 從相簿選擇"
    if st.button(trigger_label, key=f"{prefix}_toggle_media_menu", width="stretch"):
        st.session_state[menu_key] = not is_open
        if st.session_state[menu_key] and st.session_state[mode_key] is None:
            st.session_state[mode_key] = "album"
        st.rerun()

    if not st.session_state[menu_key]:
        return None, None, None

    st.html(
        clean_html(
            f"""
            <div style="background:#FFFDF9;border:1.5px solid #C69E4B;border-radius:18px;padding:10px 12px 6px 12px;margin:4px 0 6px 0;box-shadow:0 6px 16px rgba(53,94,96,0.09);">
              <div style="font-size:11px;font-weight:700;color:#355E60;text-align:center;">
                選擇上傳方式（{context_label}）
              </div>
              <div style="font-size:10px;color:#6A787A;text-align:center;margin-top:2px;">
                點選下方任一來源，立即開啟相機、錄影或手機相簿
              </div>
            </div>
            """
        )
    )

    c1, c2, c3 = st.columns(3)
    modes = [
        (c1, "camera", "📷\n拍照"),
        (c2, "video", "🎥\n錄影"),
        (c3, "album", "🖼️\n相簿選擇"),
    ]
    for col, m_key, m_label in modes:
        with col:
            is_sel = st.session_state[mode_key] == m_key
            if st.button(
                m_label,
                key=f"{prefix}_mode_{m_key}",
                type="primary" if is_sel else "secondary",
                width="stretch",
            ):
                st.session_state[mode_key] = m_key
                st.rerun()

    current_mode = st.session_state[mode_key]
    if current_mode == "camera":
        cam_file = st.camera_input(
            f"📷 開啟相機拍照（{context_label}）",
            key=f"{prefix}_cam_input",
        )
        if cam_file is not None:
            data = cam_file.getvalue()
            st.image(data, caption="已拍攝照片預覽", width="stretch")
            return data, "image", cam_file.name
    elif current_mode == "video":
        st.caption("📱 手機點選瀏覽時可直接選擇「錄影」或「相簿影片」（支援 MP4 / MOV / WebM）")
        vid_file = st.file_uploader(
            f"🎥 錄製或選擇影片（{context_label}）",
            type=["mp4", "mov", "webm", "m4v"],
            key=f"{prefix}_vid_input",
        )
        if vid_file is not None:
            data = vid_file.getvalue()
            st.video(data)
            return data, "video", vid_file.name
    elif current_mode == "album":
        st.caption("📱 支援從 iPhone / Android 相簿選取照片（JPG / PNG / WebP / HEIC）")
        img_file = st.file_uploader(
            f"🖼️ 從手機相簿選擇照片（{context_label}）",
            type=["jpg", "jpeg", "png", "webp", "heic"],
            key=f"{prefix}_alb_input",
        )
        if img_file is not None:
            data = img_file.getvalue()
            st.image(data, caption="已選取相簿照片預覽", width="stretch")
            return data, "image", img_file.name

    return None, None, None


def get_scenic_svg(
    scene: str,
    locked: bool = False,
    width: str = "100%",
    height: str = "100%",
    uid: str = "x",
) -> str:
    """產生旅行手帳水彩插畫風景點縮圖／拼圖 SVG（無多餘縮排，直接兼容 st.html）。"""
    opacity = "0.42" if locked else "1"
    filter_style = "filter:grayscale(65%);" if locked else ""

    scenes = {
        "colosseum": """
          <rect width="120" height="120" fill="#E7C496"/>
          <rect width="120" height="48" fill="#F7E5C8"/>
          <rect y="84" width="120" height="36" fill="#C89B6E"/>
          <circle cx="92" cy="28" r="14" fill="#FBEAC7" opacity="0.85"/>
          <path d="M0 92 Q60 82 120 90 L120 120 L0 120 Z" fill="#4C7C7E" opacity="0.28"/>
          <path d="M16 92 L16 54 Q60 40 104 54 L104 92 Z" fill="#D8B384" stroke="#7E5B37" stroke-width="1.5"/>
          <path d="M24 92 L24 64 A6 8 0 0 1 36 64 L36 92 Z" fill="#8C6743"/>
          <path d="M44 92 L44 61 A6 8 0 0 1 56 61 L56 92 Z" fill="#8C6743"/>
          <path d="M64 92 L64 61 A6 8 0 0 1 76 61 L76 92 Z" fill="#8C6743"/>
          <path d="M84 92 L84 64 A6 8 0 0 1 96 64 L96 92 Z" fill="#8C6743"/>
          <path d="M20 53 Q60 41 100 53" stroke="#FAF7F2" stroke-width="1.4" fill="none" opacity="0.7"/>
          <ellipse cx="14" cy="94" rx="8" ry="4" fill="#355E60"/>
          <rect x="13" y="76" width="2" height="18" fill="#355E60"/>
        """,
        "pantheon": """
          <rect width="120" height="120" fill="#F6EFE2"/>
          <rect width="120" height="52" fill="#DCE8E8"/>
          <polygon points="60,12 36,96 84,96" fill="#FBE8B6" opacity="0.55"/>
          <path d="M22 52 Q60 18 98 52 Z" fill="#C69E4B" opacity="0.78" stroke="#6B5125" stroke-width="1.3"/>
          <ellipse cx="60" cy="29" rx="7" ry="3" fill="#FAF7F2"/>
          <polygon points="18,54 60,36 102,54" fill="#EFE7D6" stroke="#6E5A3E" stroke-width="1.4"/>
          <rect x="22" y="54" width="76" height="38" fill="#FAF7F2" stroke="#6E5A3E" stroke-width="1.2"/>
          <g fill="#4C7C7E" opacity="0.75">
            <rect x="28" y="57" width="6" height="35" rx="1"/>
            <rect x="44" y="57" width="6" height="35" rx="1"/>
            <rect x="70" y="57" width="6" height="35" rx="1"/>
            <rect x="86" y="57" width="6" height="35" rx="1"/>
          </g>
          <rect x="54" y="64" width="12" height="28" rx="6" fill="#355E60"/>
          <rect x="0" y="92" width="120" height="28" fill="#D5CBB8"/>
        """,
        "vatican": """
          <rect width="120" height="120" fill="#FAF2E4"/>
          <rect width="120" height="46" fill="#CFE0E0"/>
          <circle cx="28" cy="28" r="11" fill="#FBE8B2"/>
          <path d="M40 55 Q60 18 80 55 Z" fill="#4C7C7E" stroke="#355E60" stroke-width="1.4"/>
          <rect x="57" y="16" width="6" height="9" rx="1" fill="#C69E4B"/>
          <line x1="60" y1="10" x2="60" y2="16" stroke="#C69E4B" stroke-width="1.8"/>
          <rect x="36" y="54" width="48" height="18" fill="#FAF7F2" stroke="#7A6B54" stroke-width="1.2"/>
          <rect x="18" y="70" width="84" height="24" fill="#EFE7D8" stroke="#7A6B54" stroke-width="1.2"/>
          <path d="M0 95 L120 95 L120 120 L0 120 Z" fill="#D9D0BE"/>
          <rect x="58" y="88" width="4" height="16" fill="#C69E4B"/>
          <polygon points="57,88 60,80 63,88" fill="#C69E4B"/>
        """,
        "trevi": """
          <rect width="120" height="120" fill="#355E60"/>
          <rect width="120" height="42" fill="#29484B"/>
          <rect y="84" width="120" height="36" fill="#4C7C7E"/>
          <circle cx="26" cy="22" r="1.5" fill="#FBE8B6"/>
          <circle cx="94" cy="18" r="1.8" fill="#FBE8B6"/>
          <circle cx="78" cy="29" r="1.2" fill="#FBE8B6"/>
          <rect x="16" y="24" width="88" height="54" rx="4" fill="#EFE8DA" stroke="#C69E4B" stroke-width="1.3"/>
          <path d="M46 78 L46 44 A14 14 0 0 1 74 44 L74 78 Z" fill="#4C7C7E" opacity="0.45"/>
          <circle cx="60" cy="49" r="7" fill="#C69E4B"/>
          <path d="M51 74 Q60 55 69 74 Z" fill="#D4B26A"/>
          <ellipse cx="60" cy="92" rx="46" ry="14" fill="#70A7A9" stroke="#FAF7F2" stroke-width="1.5"/>
          <ellipse cx="60" cy="91" rx="34" ry="8" fill="#9BC8C9" opacity="0.7"/>
          <circle cx="74" cy="87" r="3" fill="#F2D078"/>
          <path d="M74 87 Q84 72 92 64" stroke="#F2D078" stroke-width="1.4" stroke-dasharray="2.5 2" fill="none"/>
        """,
        "underground": """
          <rect width="120" height="120" fill="#2A4446"/>
          <path d="M12 108 L12 46 A48 42 0 0 1 108 46 L108 108 Z" fill="#355E60" stroke="#C69E4B" stroke-width="1.5"/>
          <path d="M28 108 L28 54 A32 30 0 0 1 92 54 L92 108 Z" fill="#22383A"/>
          <ellipse cx="60" cy="96" rx="36" ry="9" fill="#5D9496" opacity="0.8"/>
          <circle cx="60" cy="46" r="9" fill="#C69E4B" opacity="0.85"/>
          <path d="M60 39 L60 53 M53 46 L67 46" stroke="#FAF7F2" stroke-width="1.5"/>
        """,
        "palace": """
          <rect width="120" height="120" fill="#3B2E28"/>
          <rect x="14" y="16" width="92" height="72" rx="8" fill="#5A4234" stroke="#C69E4B" stroke-width="1.5"/>
          <line x1="60" y1="16" x2="60" y2="34" stroke="#C69E4B" stroke-width="1.6"/>
          <circle cx="60" cy="38" r="10" fill="none" stroke="#F2D078" stroke-width="1.4"/>
          <circle cx="52" cy="36" r="2.2" fill="#FCE59B"/>
          <circle cx="60" cy="33" r="2.5" fill="#FCE59B"/>
          <circle cx="68" cy="36" r="2.2" fill="#FCE59B"/>
          <rect x="24" y="74" width="72" height="14" rx="3" fill="#FAF7F2"/>
          <rect x="46" y="62" width="3" height="12" fill="#FBE8B6"/>
          <rect x="71" y="62" width="3" height="12" fill="#FBE8B6"/>
          <circle cx="47.5" cy="59" r="3" fill="#F2B84B"/>
          <circle cx="72.5" cy="59" r="3" fill="#F2B84B"/>
        """,
        "arch": """
          <rect width="120" height="120" fill="#EDE4D3"/>
          <circle cx="30" cy="28" r="12" fill="#E6BC72" opacity="0.7"/>
          <rect x="22" y="34" width="76" height="62" fill="#DFC9A6" stroke="#7C6344" stroke-width="1.4"/>
          <path d="M44 96 L44 60 A16 16 0 0 1 76 60 L76 96 Z" fill="#4C7C7E" opacity="0.7"/>
          <rect x="18" y="30" width="84" height="10" fill="#C69E4B" opacity="0.75"/>
          <rect x="0" y="96" width="120" height="24" fill="#B9AA92"/>
        """,
        "coffee": """
          <rect width="120" height="120" fill="#F7EFE2"/>
          <circle cx="60" cy="68" r="34" fill="#EAE0CE"/>
          <path d="M36 52 L84 52 L78 84 Q60 92 42 84 Z" fill="#FAF7F2" stroke="#355E60" stroke-width="1.8"/>
          <path d="M82 57 Q95 57 95 68 Q95 77 80 77" fill="none" stroke="#355E60" stroke-width="2.5"/>
          <ellipse cx="60" cy="52" rx="22" ry="6" fill="#7A4F2B"/>
          <path d="M50 38 Q46 30 52 24 M62 36 Q58 28 64 21 M72 39 Q68 31 74 25" stroke="#C69E4B" stroke-width="2" fill="none" stroke-linecap="round"/>
        """,
        "bridge": """
          <rect width="120" height="120" fill="#DCE7E7"/>
          <circle cx="88" cy="28" r="12" fill="#F7DF9C"/>
          <path d="M0 78 Q60 72 120 78 L120 120 L0 120 Z" fill="#4C7C7E" opacity="0.75"/>
          <path d="M8 78 L112 78 L112 62 L8 62 Z" fill="#DFD2BC" stroke="#7A6549" stroke-width="1.2"/>
          <path d="M22 78 A14 13 0 0 1 50 78 Z" fill="#355E60"/>
          <path d="M70 78 A14 13 0 0 1 98 78 Z" fill="#355E60"/>
          <line x1="22" y1="62" x2="22" y2="52" stroke="#C69E4B" stroke-width="2"/>
          <line x1="60" y1="62" x2="60" y2="50" stroke="#C69E4B" stroke-width="2"/>
          <line x1="98" y1="62" x2="98" y2="52" stroke="#C69E4B" stroke-width="2"/>
        """,
    }
    inner = scenes.get(scene, scenes["colosseum"])
    return clean_html(
        f"""
        <svg viewBox="0 0 120 120" width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg"
             style="display:block;opacity:{opacity};{filter_style}">
          {inner}
        </svg>
        """
    )
