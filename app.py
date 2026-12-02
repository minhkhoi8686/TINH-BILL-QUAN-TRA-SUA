import base64
import mimetypes
import os
from datetime import datetime
import streamlit as st

st.set_page_config(
    page_title="POS Trà Sữa",
    page_icon="🧋",
    layout="wide",
    initial_sidebar_state="collapsed",
)

TEN_QUAN = "TRÀ SỮA CỦA BẠN"
SLOGAN = "Đậm vị trà — Chuẩn vị trân châu"
BANNER_IMG = "3.png"  # Đổi thành tên file ảnh trong repo (vd: "3.png") hoặc link "https://..."

MENU = {
    "Trà Sữa Truyền Thống": 25000,
    "Trà Sữa Trân Châu Đường Đen": 32000,
    "Trà Sữa Matcha Nhật Bản": 35000,
    "Trà Đào Cam Sả": 30000,
    "Trà Vải Hoa Hồng": 30000,
    "Hồng Trà Kem Cheese": 34000,
    "Trà Sữa Oolong Nướng": 29000,
    "Sữa Tươi Trân Châu Đường Đen": 35000,
}

SIZES = {
    "Size M (+0đ)": 0,
    "Size L (+5.000đ)": 5000,
}

TOPPINGS = {
    "Trân châu đen": {"price": 5000, "img": "toppings/tran_chau_den.jpg"},
    "Trân châu trắng": {"price": 6000, "img": "toppings/tran_chau_trang.jpg"},
    "Pudding trứng": {"price": 7000, "img": "toppings/pudding_trung.jpg"},
    "Kem Cheese": {"price": 10000, "img": "toppings/kem_cheese.jpg"},
}

if "cart" not in st.session_state:
    st.session_state.cart = []

if "orders" not in st.session_state:
    st.session_state.orders = []


def format_vnd(amount: float) -> str:
    return f"{amount:,.0f} đ".replace(",", ".")


def get_banner_src(img_path: str) -> str | None:
    if not img_path:
        return None
    if img_path.startswith(("http://", "https://")):
        return img_path
    if os.path.exists(img_path):
        mime_type, _ = mimetypes.guess_type(img_path)
        mime_type = mime_type or "image/png"
        with open(img_path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
        return f"data:{mime_type};base64,{encoded}"
    return None


def render_banner():
    st.markdown(
        """
        <style>
        .hero-banner {
            position: relative;
            border-radius: 14px;
            overflow: hidden;
            margin-bottom: 16px;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.14);
        }
        .hero-banner img {
            width: 100%;
            height: 200px;
            object-fit: cover;
            display: block;
            filter: brightness(0.60);
        }
        .hero-overlay {
            position: absolute;
            inset: 0;
            display: flex;
            flex-direction: column;
            justify-content: center;
            padding: 0 28px;
            color: #ffffff;
        }
        .hero-title {
            font-size: 32px;
            font-weight: 800;
            margin: 0;
            text-shadow: 0 2px 8px rgba(0, 0, 0, 0.45);
        }
        .hero-slogan {
            font-size: 15px;
            margin-top: 6px;
            opacity: 0.96;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    src = get_banner_src(BANNER_IMG)
    if src:
        st.markdown(
            f"""
            <div class="hero-banner">
                <img src="{src}" alt="Banner quán">
                <div class="hero-overlay">
                    <p class="hero-title">🧋 {TEN_QUAN}</p>
                    <p class="hero-slogan">{SLOGAN}</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.title(f"🧋 {TEN_QUAN}")
        st.caption(f"{SLOGAN} — (Chưa thấy ảnh banner: `{BANNER_IMG}`)")


def show_topping_gallery():
    if not TOPPINGS:
        return
    st.markdown("**Ảnh tham khảo topping:**")
    t_cols = st.columns(len(TOPPINGS))
    for idx, (t_name, t_info) in enumerate(TOPPINGS.items()):
        with t_cols[idx]:
            img_p = t_info.get("img", "")
            if img_p.startswith(("http://", "https://")) or os.path.exists(img_p):
                st.image(img_p, caption=f"{t_name} (+{format_vnd(t_info['price'])})", use_container_width=True)
            else:
                st.caption(f"(Thiếu ảnh: {t_name})")


# --- 1. BANNER & THỐNG KÊ CA ---
render_banner()

total_shift_revenue = sum(o["total"] for o in st.session_state.orders)
m1, m2, m3 = st.columns(3)
m1.metric("Đơn đã thanh toán", len(st.session_state.orders))
m2.metric("Tổng ly đã bán", sum(o["cups"] for o in st.session_state.orders))
m3.metric("Doanh thu ca này", format_vnd(total_shift_revenue))

st.divider()

# --- 2. CHỌN MÓN & BILL ---
col_menu, col_cart = st.columns([1.35, 1], gap="large")

with col_menu:
    st.subheader("1. Chọn món")
    show_topping_gallery()

    with st.form("order_form", clear_on_submit=True):
        drink_name = st.selectbox(
            "Đồ uống",
            options=list(MENU.keys()),
            format_func=lambda x: f"{x} — {format_vnd(MENU[x])}",
        )

        c1, c2 = st.columns(2)
        with c1:
            size_label = st.radio("Size", options=list(SIZES.keys()))
        with c2:
            sugar_ice = st.selectbox(
                "Đường / Đá",
                ["100% đường, 100% đá", "70% đường, 70% đá", "50% đường, 50% đá", "Không đường, ít đá"],
            )

        selected_toppings = st.multiselect(
            "Topping",
            options=list(TOPPINGS.keys()),
            format_func=lambda x: f"{x} (+{format_vnd(TOPPINGS[x]['price'])})",
        )
        qty = st.number_input("Số lượng", min_value=1, max_value=50, value=1, step=1)

        if st.form_submit_button("➕ Thêm vào bill", use_container_width=True, type="primary"):
            unit_price = (
                MENU[drink_name]
                + SIZES[size_label]
                + sum(TOPPINGS[t]["price"] for t in selected_toppings)
            )
            clean_size = size_label.split(" (")[0]
            item_key = f"{drink_name}|{clean_size}|{','.join(selected_toppings)}|{sugar_ice}"

            for item in st.session_state.cart:
                if item["key"] == item_key:
                    item["qty"] += qty
                    break
            else:
                st.session_state.cart.append(
                    {
                        "key": item_key,
                        "name": drink_name,
                        "size": clean_size,
                        "toppings": selected_toppings,
                        "note": sugar_ice,
                        "unit_price": unit_price,
                        "qty": qty,
                    }
                )
            st.rerun()

with col_cart:
    st.subheader("2. Bill hiện tại")

    if not st.session_state.cart:
        st.info("Chưa có món nào trong bill.")
    else:
        total_cups = 0
        subtotal = 0

        for idx, item in enumerate(st.session_state.cart):
            line_total = item["unit_price"] * item["qty"]
            total_cups += item["qty"]
            subtotal += line_total

            with st.container(border=True):
                left, right = st.columns([3.5, 1])
                with left:
                    st.markdown(f"**{item['name']} ({item['size']})** × `{item['qty']}`")
                    topping_txt = ", ".join(item["toppings"]) if item["toppings"] else "Không topping"
                    st.caption(f"{topping_txt} • {item['note']}")
                    st.markdown(f"**{format_vnd(line_total)}**")
                with right:
                    if st.button("Xóa", key=f"rm_{idx}", use_container_width=True):
                        st.session_state.cart.pop(idx)
                        st.rerun()

        st.divider()
        discount_pct = st.number_input("Giảm giá (%)", min_value=0, max_value=100, value=0, step=5)
        discount_val = subtotal * (discount_pct / 100)
        final_total = subtotal - discount_val

        st.write(f"Tổng số ly: **{total_cups}**")
        if discount_pct > 0:
            st.write(f"Tạm tính: {format_vnd(subtotal)} | Giảm ({discount_pct}%): -{format_vnd(discount_val)}")
        st.markdown(f"### TỔNG CỘNG: :red[{format_vnd(final_total)}]")

        cash_given = st.number_input("Tiền khách đưa", min_value=0, value=int(final_total), step=5000)
        change = cash_given - final_total
        if change >= 0:
            st.success(f"Tiền thừa: **{format_vnd(change)}**")
        else:
            st.warning(f"Còn thiếu: **{format_vnd(abs(change))}**")

        b1, b2 = st.columns(2)
        with b1:
            if st.button("Hủy bill", use_container_width=True):
                st.session_state.cart = []
                st.rerun()
        with b2:
            if st.button("Thanh toán", type="primary", use_container_width=True):
                st.session_state.orders.insert(
                    0,
                    {
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "cups": total_cups,
                        "total": final_total,
                        "summary": ", ".join(f"{i['name']} ({i['size']}) x{i['qty']}" for i in st.session_state.cart),
                    },
                )
                st.balloons()
                st.session_state.cart = []
                st.rerun()

# --- 3. LỊCH SỬ ĐƠN ---
if st.session_state.orders:
    st.divider()
    st.subheader("3. Lịch sử đơn trong ca")
    for order in st.session_state.orders:
        st.markdown(f"- **{order['time']}** — `{order['cups']} ly` — **{format_vnd(order['total'])}** — {order['summary']}")
