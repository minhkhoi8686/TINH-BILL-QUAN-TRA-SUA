
def admin_page():
    st.title("🔐 TRANG QUẢN TRỊ")
    st.caption("Hệ thống quản lý cửa hàng trà sữa")

    # Đăng nhập
    if not st.session_state.admin_authenticated:
        st.subheader("Đăng nhập quản trị viên")

        with st.form("admin_login"):
            password = st.text_input(
                "Mật khẩu Admin",
                type="password"
            )
            login = st.form_submit_button(
                "Đăng nhập",
                use_container_width=True
            )

            if login:
                if hmac.compare_digest(
                    password,
                    str(ADMIN_PASSWORD)
                ):
                    st.session_state.admin_authenticated = True
                    st.rerun()
                else:
                    st.error("Mật khẩu không chính xác!")

        return

    # Đăng xuất
    if st.button("🚪 Đăng xuất Admin"):
        st.session_state.admin_authenticated = False
        st.rerun()

    st.divider()

    tab1, tab2, tab3 = st.tabs([
        "📊 Tổng quan",
        "🍹 Quản lý menu",
        "📋 Đơn hàng"
    ])

    # TAB 1: TỔNG QUAN
    with tab1:
        orders = st.session_state.orders

        revenue = sum(o["total"] for o in orders)
        cups = sum(o["cups"] for o in orders)

        c1, c2, c3 = st.columns(3)

        c1.metric("Tổng đơn hàng", len(orders))
        c2.metric("Tổng ly đã bán", cups)
        c3.metric("Tổng doanh thu", format_vnd(revenue))

        st.subheader("Đơn hàng gần đây")

        if orders:
            for order in orders:
                st.write(
                    f"🕒 {order['time']} | "
                    f"{order['cups']} ly | "
                    f"**{format_vnd(order['total'])}**"
                )
                st.caption(order["summary"])
        else:
            st.info("Chưa có đơn hàng.")

    # TAB 2: QUẢN LÝ MENU
    with tab2:
        st.subheader("Danh sách đồ uống")

        for name, price in list(st.session_state.menu.items()):
            with st.container(border=True):
                c1, c2, c3 = st.columns([3, 2, 1])

                c1.write(f"**{name}**")
                c2.write(format_vnd(price))

                if c3.button("Xóa", key=f"delete_{name}"):
                    del st.session_state.menu[name]
                    st.rerun()

                with st.expander("Chỉnh sửa"):
                    new_name = st.text_input(
                        "Tên món",
                        value=name,
                        key=f"name_{name}"
                    )

                    new_price = st.number_input(
                        "Giá bán",
                        min_value=0,
                        value=int(price),
                        step=1000,
                        key=f"price_{name}"
                    )

                    if st.button(
                        "Lưu thay đổi",
                        key=f"save_{name}"
                    ):
                        if new_name.strip():
                            del st.session_state.menu[name]
                            st.session_state.menu[
                                new_name.strip()
                            ] = new_price
                            st.rerun()
                        else:
                            st.error("Tên món không được để trống.")

        st.divider()
        st.subheader("➕ Thêm đồ uống mới")

        with st.form("add_drink"):
            drink_name = st.text_input("Tên đồ uống")
            drink_price = st.number_input(
                "Giá bán (VNĐ)",
                min_value=0,
                value=25000,
                step=1000
            )

            add = st.form_submit_button(
                "Thêm món",
                use_container_width=True
            )

            if add:
                if not drink_name.strip():
                    st.error("Vui lòng nhập tên món.")
                elif drink_name.strip() in st.session_state.menu:
                    st.error("Món này đã tồn tại.")
                else:
                    st.session_state.menu[
                        drink_name.strip()
                    ] = drink_price
                    st.success("Đã thêm món mới!")
                    st.rerun()

        # QUẢN LÝ TOPPING
        st.divider()
        st.subheader("🧋 Quản lý topping")

        for name, info in list(st.session_state.toppings.items()):
            c1, c2, c3 = st.columns([3, 2, 1])

            c1.write(name)
            c2.write(format_vnd(info["price"]))

            if c3.button("Xóa", key=f"del_top_{name}"):
                del st.session_state.toppings[name]
                st.rerun()

            with st.expander(f"Sửa {name}"):
                new_price = st.number_input(
                    "Giá topping",
                    min_value=0,
                    value=int(info["price"]),
                    step=1000,
                    key=f"top_price_{name}"
                )

                if st.button("Lưu giá", key=f"save_top_{name}"):
                    st.session_state.toppings[name]["price"] = new_price
                    st.rerun()

        with st.form("add_topping"):
            new_top = st.text_input("Tên topping mới")
            top_price = st.number_input(
                "Giá topping mới",
                min_value=0,
                value=5000,
                step=1000
            )

            if st.form_submit_button("Thêm topping"):
                if not new_top.strip():
                    st.error("Vui lòng nhập tên topping.")
                elif new_top.strip() in st.session_state.toppings:
                    st.error("Topping đã tồn tại.")
                else:
                    st.session_state.toppings[new_top.strip()] = {
                        "price": top_price,
                        "img": ""
                    }
                    st.rerun()

    # TAB 3: ĐƠN HÀNG
    with tab3:
        st.subheader("📋 Lịch sử đơn hàng")

        if not st.session_state.orders:
            st.info("Chưa có đơn hàng nào.")
        else:
            for i, order in enumerate(st.session_state.orders):
                with st.expander(
                    f"Đơn #{len(st.session_state.orders)-i} "
                    f"| {order['time']} "
                    f"| {format_vnd(order['total'])}"
                ):
                    st.write("Số ly:", order["cups"])
                    st.write("Chi tiết:", order["summary"])
                    st.write(
                        "Tổng tiền:",
                        format_vnd(order["total"])
                    )


# Chuyển trang
page = st.sidebar.radio("Chọn chức năng", ["Bán hàng", "Trang Admin"])
    admin_page()
    st.stop()
