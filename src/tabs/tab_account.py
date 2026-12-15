"""分頁五：我的帳號、登入資訊、系統設定與永信官方旅遊資訊跳轉。"""

from __future__ import annotations

import streamlit as st

from src.components import clean_html
from src.data import TRIP_INFO
from src.state import (
    get_total_points,
    get_total_puzzle_count,
    reset_demo_state,
)


def render_tab_account() -> None:
    """渲染分頁五：帳號、登入資訊與設定介面。"""
    points = get_total_points()
    puzzles = get_total_puzzle_count()

    if st.session_state.is_logged_in:
        avatar_char = (st.session_state.user_name or "旅")[:1]
        st.html(
            clean_html(
                f"""
                <div class="ee-card-teal">
                  <div style="display:flex;align-items:center;gap:12px;">
                    <div style="width:48px;height:48px;border-radius:50%;background:linear-gradient(135deg,#C69E4B,#E5C67A);color:#243133;font-size:20px;font-weight:700;display:flex;align-items:center;justify-content:center;border:2px solid #FAF7F2;flex-shrink:0;">
                      {avatar_char}
                    </div>
                    <div style="flex:1;min-width:0;">
                      <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
                        <span class="ee-serif" style="font-size:15.5px;font-weight:700;color:#FAF7F2;">{st.session_state.user_name}</span>
                        <span class="ee-pill-gold" style="background:rgba(250,247,242,0.92);font-size:10px;">🏅 {st.session_state.user_tier}</span>
                      </div>
                      <div style="font-size:10.5px;color:#DFECEC;margin-top:3px;">
                        登入方式：{st.session_state.login_provider}
                      </div>
                      <div style="font-size:10.5px;color:#F7DF9C;margin-top:2px;">
                        參團編號：{TRIP_INFO['group_code']}
                      </div>
                    </div>
                  </div>
                  <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:11px;">
                    <div style="background:rgba(250,247,242,0.12);border-radius:12px;padding:7px 10px;text-align:center;">
                      <div style="font-size:10px;color:#DFECEC;">可用累積積分</div>
                      <div style="font-size:14px;font-weight:700;color:#F7DF9C;">{points:,} pts</div>
                    </div>
                    <div style="background:rgba(250,247,242,0.12);border-radius:12px;padding:7px 10px;text-align:center;">
                      <div style="font-size:10px;color:#DFECEC;">跨旅程拼圖數</div>
                      <div style="font-size:14px;font-weight:700;color:#F7DF9C;">{puzzles} / 15 張</div>
                    </div>
                  </div>
                </div>
                """
            )
        )

        st.html(
            clean_html(
                f"""
                <div class="ee-card">
                  <div style="font-size:12.5px;font-weight:700;color:#355E60;margin-bottom:6px;">🪪 會員帳號綁定資訊</div>
                  <div style="font-size:11.5px;color:#475456;line-height:1.7;">
                    • <b>綁定信箱：</b>{st.session_state.user_email}<br/>
                    • <b>聯絡手機：</b>{st.session_state.user_phone}<br/>
                    • <b>實體禮盒寄送：</b>{st.session_state.shipping_address}
                  </div>
                </div>
                """
            )
        )

        if st.button("🚪 切換為未登入畫面（測試登入頁）", key="btn_demo_logout", width="stretch"):
            st.session_state.is_logged_in = False
            st.rerun()
    else:
        st.html(
            clean_html(
                """
                <div class="ee-card-soft" style="text-align:center;border:1.5px solid #C69E4B;">
                  <div style="font-size:28px;">🧭</div>
                  <div class="ee-serif" style="font-size:15.5px;font-weight:700;color:#355E60;margin-top:4px;">
                    登入永信旅行社數位護照
                  </div>
                  <div style="font-size:11.5px;color:#475456;margin-top:4px;line-height:1.5;">
                    同步您的歐洲拼圖進度、優惠券與實體禮盒寄送資訊
                  </div>
                </div>
                """
            )
        )
        c1, c2 = st.columns(2)
        with c1:
            if st.button("💬 LINE 快速登入", key="btn_login_line", type="primary", width="stretch"):
                st.session_state.is_logged_in = True
                st.session_state.login_provider = "LINE 官方帳號快速登入"
                st.rerun()
        with c2:
            if st.button("🍎 Apple / Google 登入", key="btn_login_apple", width="stretch"):
                st.session_state.is_logged_in = True
                st.session_state.login_provider = "Apple ID 快速登入"
                st.rerun()

        with st.expander("🔑 使用會員編號／Email 登入", expanded=False):
            email_in = st.text_input("會員 Email", value=st.session_state.user_email, key="login_email_in")
            _ = st.text_input("密碼或參團驗證碼", value="••••••••", type="password", key="login_pwd_in")
            if st.button("立即登入護照", key="btn_login_email", type="primary", width="stretch"):
                st.session_state.user_email = email_in
                st.session_state.is_logged_in = True
                st.session_state.login_provider = "永信會員帳號密碼登入"
                st.rerun()

    # 永信旅行社官方網站與旅遊資訊跳轉區
    st.html(
        clean_html(
            """
            <div class="ee-card-soft" style="margin-top:8px;border-left:4px solid #355E60;">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <div style="font-size:13px;font-weight:700;color:#355E60;">🌐 永信旅遊資訊與官方頻道</div>
                <span class="ee-pill-teal">Ever Express</span>
              </div>
              <div style="font-size:11.5px;color:#475456;line-height:1.5;margin-top:5px;">
                想查看更多歐洲尊榮微包團行程、出團日期與最新優惠？點擊下方按鈕可直接跳轉永信旅行社官方網站。
              </div>
            </div>
            """
        )
    )
    st.link_button(
        "🌐 前往永信旅行社官方網站（ystravel.com.tw）",
        "https://www.ystravel.com.tw/",
        type="primary",
        width="stretch",
    )
    st.link_button(
        "✈️ 瀏覽最新歐洲旅遊行程與檔期資訊",
        "https://www.ystravel.com.tw/",
        width="stretch",
    )

    # 實體拼圖預設收件資料設定
    with st.expander("📦 編輯實體拼圖禮盒預設收件資訊", expanded=False):
        name_val = st.text_input("收件人姓名", value=st.session_state.user_name, key="acc_name_in")
        phone_val = st.text_input("聯絡電話", value=st.session_state.user_phone, key="acc_phone_in")
        addr_val = st.text_input("寄送地址", value=st.session_state.shipping_address, key="acc_addr_in")
        if st.button("💾 儲存收件設定", key="btn_save_shipping", type="primary", width="stretch"):
            st.session_state.user_name = name_val.strip() or "林雅婷"
            st.session_state.user_phone = phone_val.strip() or "0912-345-678"
            st.session_state.shipping_address = addr_val.strip() or "台北市中山區松江路 123 號 8 樓"
            st.success("已更新收件設定！分頁三實體拼圖預覽將同步顯示。")

    # 通知與權限設定
    with st.expander("⚙️ 通知推播與相簿權限設定", expanded=False):
        st.session_state.notify_quests = st.toggle(
            "🔔 每日任務與集合時間提醒",
            value=st.session_state.notify_quests,
            key="tog_notify_quests",
        )
        st.session_state.notify_coupons = st.toggle(
            "🎟️ 優惠券與回購折扣通知",
            value=st.session_state.notify_coupons,
            key="tog_notify_coupons",
        )
        st.session_state.auto_sync_album = st.toggle(
            "🖼️ 自動備份打卡照片至歐洲護照",
            value=st.session_state.auto_sync_album,
            key="tog_auto_sync",
        )

    if st.button("🔄 重設所有原型互動狀態", key="btn_account_reset", width="stretch"):
        reset_demo_state()
        st.rerun()

    st.html(
        '<div style="text-align:center;font-size:10px;color:#7B8789;margin-top:6px;">本原型介面為概念展示用途，行程資料與優惠內容僅供模擬示意。</div>'
    )
