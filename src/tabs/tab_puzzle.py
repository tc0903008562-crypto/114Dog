"""分頁三：我的專屬照片拼圖（3×3 胡桃木框、5/10/15 張階梯集點與 9:16 IG 限動海報生成）。"""

from __future__ import annotations

import base64
import glob
import io
import os
import urllib.parse

from PIL import Image, ImageDraw, ImageFont, ImageOps
import streamlit as st

from src.components import clean_html, get_scenic_svg
from src.data import PUZZLE_MILESTONES, PUZZLE_PIECES, TRIP_INFO
from src.state import get_puzzle_pieces_unlocked_count, get_total_puzzle_count


def _image_bytes_to_tag(data: bytes, style: str) -> str:
    b64 = base64.b64encode(data).decode("ascii")
    return f'<img src="data:image/jpeg;base64,{b64}" style="{style}" />'


def _load_cjk_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """跨平台載入支援繁體中文的字型（Windows 與 Linux / Streamlit Cloud 皆可使用）。"""
    candidates = [
        r"C:\Windows\Fonts\NotoSansTC-VF.ttf",
        r"C:\Windows\Fonts\msjhbd.ttc",
        r"C:\Windows\Fonts\msjh.ttc",
        r"C:\Windows\Fonts\mingliu.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue

    for path in glob.glob("/usr/share/fonts/**/*Noto*.*", recursive=True):
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            continue

    return ImageFont.load_default()


def _generate_ig_story_png(
    total_puzzles: int,
    unlocked_pieces: int,
    user_name: str,
    user_tier: str,
    trevi_unlocked: bool,
    media_bytes: bytes | None,
    media_kind: str | None,
) -> bytes:
    """即時合成 1080×1920（9:16）IG 限時動態專屬成就海報 PNG。"""
    w, h = 1080, 1920
    img = Image.new("RGB", (w, h), "#355E60")
    draw = ImageDraw.Draw(img)

    # 背景漸層（莫蘭迪藍綠深淺過渡）
    for y in range(h):
        ratio = y / h
        r = int(53 * (1 - ratio) + 34 * ratio)
        g = int(94 * (1 - ratio) + 64 * ratio)
        b = int(96 * (1 - ratio) + 66 * ratio)
        draw.line([(0, y), (w, y)], fill=(r, g, b))

    # 外層質感金細框
    draw.rounded_rectangle([(36, 36), (w - 36, h - 36)], radius=54, outline="#C69E4B", width=5)
    draw.rounded_rectangle([(52, 52), (w - 52, h - 52)], radius=44, outline="#7FA3A5", width=2)

    f_small = _load_cjk_font(30)
    f_badge = _load_cjk_font(32)
    f_body = _load_cjk_font(38)
    f_sub = _load_cjk_font(44)
    f_title = _load_cjk_font(62)

    # 頂部品牌膠囊與標語
    draw.rounded_rectangle([(84, 96), (620, 162)], radius=33, fill="#2A4B4D", outline="#C69E4B", width=2)
    draw.text((114, 111), "EVER EXPRESS | 永信旅行社", font=f_small, fill="#F7DF9C")
    draw.rounded_rectangle([(740, 96), (996, 162)], radius=33, fill="#C69E4B")
    draw.text((776, 111), "2026 羅馬", font=f_small, fill="#243133")

    draw.text((88, 212), "歐洲走一回，回憶永相隨", font=f_title, fill="#FAF7F2")
    draw.text((88, 296), f"{TRIP_INFO['title']}", font=f_small, fill="#D8E6E6")

    # 中央暖米白旅行手帳主卡
    card_box = [(78, 375), (w - 78, 1625)]
    draw.rounded_rectangle(card_box, radius=46, fill="#FAF7F2", outline="#C69E4B", width=4)

    # 拍立得主圖框
    photo_box = (128, 425, w - 128, 1085)
    pw = photo_box[2] - photo_box[0]
    ph = photo_box[3] - photo_box[1]

    embedded_ok = False
    if media_bytes and media_kind == "image":
        try:
            user_img = Image.open(io.BytesIO(media_bytes)).convert("RGB")
            cropped = ImageOps.fit(user_img, (pw, ph), method=Image.Resampling.LANCZOS)
            img.paste(cropped, (photo_box[0], photo_box[1]))
            embedded_ok = True
        except Exception:
            embedded_ok = False

    if not embedded_ok:
        # 繪製莫蘭迪羅馬日落剪影手繪插畫
        draw.rectangle(photo_box, fill="#E8D8BE")
        draw.rectangle((photo_box[0], photo_box[1], photo_box[2], photo_box[1] + 290), fill="#DCE8E8")
        draw.ellipse((720, 470, 860, 610), fill="#F7DF9C")
        # 羅馬競技場輪廓
        draw.rectangle((210, 740, 870, 960), fill="#D4B082", outline="#7E5B37", width=4)
        for ax in range(250, 830, 110):
            draw.rounded_rectangle((ax, 795, ax + 64, 960), radius=32, fill="#8C6743")
        # 台伯河前景
        draw.rectangle((photo_box[0], 960, photo_box[2], photo_box[3]), fill="#4C7C7E")
        draw.text((168, 995), "ROMA • TREVI & COLOSSEUM", font=f_small, fill="#FAF7F2")

    draw.rounded_rectangle(photo_box, radius=24, outline="#C69E4B", width=4)

    # 卡片下半部旅人成就文字
    draw.text((128, 1130), f"旅人：{user_name}（{user_tier}）", font=f_sub, fill="#355E60")
    draw.line([(128, 1200), (w - 128, 1200)], fill="#D8CFC0", width=2)

    draw.text((128, 1230), f"羅馬專屬拼圖：已完成 {unlocked_pieces} / 9 塊", font=f_body, fill="#243133")
    draw.text((128, 1292), f"跨旅程累計：第 {total_puzzles} 張歐洲拼圖", font=f_body, fill="#9A7426")

    # 徽章標籤列
    badges = ["角鬥士徽章", "美食家徽章", "聖城晨禱"]
    if trevi_unlocked:
        badges.append("許願女神徽章")
    bx, by = 128, 1380
    for b_text in badges:
        bw = len(b_text) * 34 + 44
        if bx + bw > w - 120:
            bx = 128
            by += 74
        draw.rounded_rectangle([(bx, by), (bx + bw, by + 58)], radius=29, fill="#FBF4E4", outline="#C69E4B", width=2)
        draw.text((bx + 22, by + 11), b_text, font=f_badge, fill="#355E60")
        bx += bw + 18

    draw.text((128, 1535), "「在永恆之城遇見最美好的自己」", font=f_small, fill="#6A787A")

    # 底部社群標籤與永信官網資訊
    draw.text((88, 1690), "#永信金秋羅馬   #歐洲走一回回憶永相隨", font=f_small, fill="#F7DF9C")
    draw.text((88, 1758), "永信旅行社官方網站｜www.ystravel.com.tw", font=f_small, fill="#DFECEC")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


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
            overlay = """
            <div class="ee-puzzle-overlay-text" style="background:rgba(36,49,51,0.72);color:#F7EFE2;">
              <div style="font-size:12px;">🔒</div>
              <div style="font-size:8.5px;line-height:1.25;">完成 Day 5–6 任務<br/>即可解鎖完整拼圖</div>
            </div>
            """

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
    recipient = f"{st.session_state.user_name}（{st.session_state.user_phone}）"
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
                • 收件人：{recipient}<br/>
                • 寄送地址：{st.session_state.shipping_address}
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


def _render_web_share_button(story_png: bytes) -> None:
    """在手機瀏覽器提供系統分享選單（Web Share API），可直接將排版好的海報傳進 IG / LINE。"""
    b64 = base64.b64encode(story_png).decode("ascii")
    html_code = clean_html(
        f"""
        <div style="margin:2px 0 4px 0;">
          <button id="eeShareBtn" onclick="eeShareStory()" style="
            width:100%;height:38px;border-radius:14px;border:1px solid #C69E4B;
            background:linear-gradient(135deg,#355E60 0%,#4C7C7E 100%);
            color:#FAF7F2;font-size:12.5px;font-weight:600;cursor:pointer;
            box-shadow:0 4px 12px rgba(53,94,96,0.22);
          ">📲 呼叫手機分享選單（直選 IG 限動 / LINE）</button>
          <div id="eeShareHint" style="font-size:10.5px;color:#6A787A;text-align:center;margin-top:4px;"></div>
        </div>
        <script>
          async function eeShareStory() {{
            const hint = document.getElementById('eeShareHint');
            try {{
              const res = await fetch('data:image/png;base64,{b64}');
              const blob = await res.blob();
              const file = new File([blob], 'ever_express_rome_story.png', {{ type: 'image/png' }});
              if (navigator.canShare && navigator.canShare({{ files: [file] }})) {{
                await navigator.share({{
                  files: [file],
                  title: '歐洲走一回，回憶永相隨',
                  text: '我在永信旅行社羅馬行程已解鎖專屬拼圖！'
                }});
                hint.textContent = '已開啟手機系統分享選單！';
              }} else {{
                hint.textContent = '此瀏覽器不支援直接傳檔，請點上方「下載海報」後開啟 IG 上傳發限動。';
              }}
            }} catch (e) {{
              if (e && e.name !== 'AbortError') {{
                hint.textContent = '請點上方「下載海報」存入相簿後，再點下方開啟 Instagram 發限動。';
              }}
            }}
          }}
        </script>
        """
    )
    try:
        st.html(html_code, unsafe_allow_javascript=True)
    except TypeError:
        import streamlit.components.v1 as components

        components.html(html_code, height=64)


def _render_share_card_modal(total_puzzles: int, unlocked_pieces: int) -> None:
    """9:16 IG 限動海報即時生成、下載、系統分享與 IG / LINE 跳轉彈窗。"""
    story_png = _generate_ig_story_png(
        total_puzzles=total_puzzles,
        unlocked_pieces=unlocked_pieces,
        user_name=st.session_state.user_name,
        user_tier=st.session_state.user_tier,
        trevi_unlocked=st.session_state.trevi_unlocked,
        media_bytes=st.session_state.get("trevi_media_bytes"),
        media_kind=st.session_state.get("trevi_media_kind"),
    )

    st.html(
        clean_html(
            """
            <div class="ee-card-soft" style="padding:10px 12px;margin-top:6px;">
              <div style="font-size:12.5px;font-weight:700;color:#355E60;">✨ 已為您排版好 9:16 IG 限動海報</div>
              <div style="font-size:10.5px;color:#475456;line-height:1.45;margin-top:3px;">
                因網頁瀏覽器限制無法強制寫入 IG 草稿，請<b>一鍵下載海報圖</b>或點<b>呼叫手機分享選單</b>直接選 Instagram 發限動！
              </div>
            </div>
            """
        )
    )

    st.image(story_png, caption="9:16 滿版 IG 限動專屬成就海報", width="stretch")

    st.download_button(
        "📥 一鍵下載 9:16 IG 限動海報（PNG）",
        data=story_png,
        file_name="ever_express_rome_story.png",
        mime="image/png",
        type="primary",
        width="stretch",
        key="btn_download_story_png",
    )

    _render_web_share_button(story_png)

    share_text = urllib.parse.quote(
        f"我在永信旅行社羅馬行程已完成 {unlocked_pieces}/9 塊拼圖，跨旅程累計第 {total_puzzles} 張！歐洲走一回，回憶永相隨 ✈️"
    )
    sc1, sc2 = st.columns(2)
    with sc1:
        st.link_button("📸 開啟 Instagram", "https://www.instagram.com/", width="stretch")
    with sc2:
        st.link_button("💬 傳送到 LINE", f"https://line.me/R/share?text={share_text}", width="stretch")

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
