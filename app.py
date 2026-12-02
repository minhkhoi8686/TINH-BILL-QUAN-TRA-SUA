<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>POS Tính Tiền Trà Sữa</title>
    <style>
        * { box-sizing: border-box; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 0; }
        body { background-color: #f4f6f8; display: flex; height: 100vh; overflow: hidden; }
        
        /* Cột trái: Danh sách món */
        .menu-section { width: 0.65; padding: 20px; overflow-y: auto; }
        h2 { color: #333; margin-bottom: 15px; }
        .menu-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 15px; }
        .drink-card {
            background: white; border-radius: 10px; padding: 15px; text-align: center;
            box-shadow: 0 2px 5px rgba(0,0,0,0.08); cursor: pointer; transition: 0.2s;
            border: 2px solid transparent;
        }
        .drink-card:hover { transform: translateY(-3px); border-color: #d97706; }
        .drink-name { font-weight: bold; font-size: 16px; color: #1f2937; margin-bottom: 8px; }
        .drink-price { color: #d97706; font-weight: bold; }

        /* Cột phải: Giỏ hàng / Hóa đơn */
        .cart-section {
            width: 35%; background: white; border-left: 1px solid #e5e7eb;
            display: flex; flex-direction: column; justify-content: space-between; padding: 20px;
        }
        .cart-items { flex-grow: 1; overflow-y: auto; margin-bottom: 15px; }
        .cart-item {
            display: flex; justify-content: space-between; align-items: center;
            padding: 10px 0; border-bottom: 1px dashed #e5e7eb;
        }
        .item-info { width: 60%; }
        .item-title { font-weight: bold; font-size: 15px; }
        .item-desc { font-size: 12px; color: #6b7280; margin-top: 3px; }
        .item-controls { display: flex; align-items: center; gap: 8px; }
        .btn-qty {
            background: #e5e7eb; border: none; width: 25px; height: 25px;
            border-radius: 5px; cursor: pointer; font-weight: bold;
        }
        .btn-qty:hover { background: #d1d5db; }

        /* Tổng kết tiền */
        .cart-summary { border-top: 2px solid #e5e7eb; padding-top: 15px; }
        .summary-row { display: flex; justify-content: space-between; margin-bottom: 10px; font-size: 16px; }
        .total-row { font-size: 20px; font-weight: bold; color: #dc2626; }
        .btn-checkout {
            width: 100%; padding: 15px; background: #d97706; color: white; border: none;
            border-radius: 8px; font-size: 18px; font-weight: bold; cursor: pointer; margin-top: 10px;
        }
        .btn-checkout:hover { background: #b45309; }

        /* Modal chọn Size & Topping */
        .modal {
            display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%;
            background: rgba(0,0,0,0.5); justify-content: center; align-items: center;
        }
        .modal-content { background: white; padding: 25px; border-radius: 12px; width: 400px; }
        .option-group { margin: 15px 0; }
        .option-group h4 { margin-bottom: 8px; color: #374151; }
        .option-label { display: block; margin-bottom: 6px; cursor: pointer; }
        .modal-actions { display: flex; justify-content: flex-end; gap: 10px; margin-top: 20px; }
        .btn { padding: 10px 18px; border: none; border-radius: 6px; cursor: pointer; font-weight: bold; }
        .btn-cancel { background: #e5e7eb; }
        .btn-add { background: #d97706; color: white; }
    </style>
</head>
<body>

    <!-- Khu vực chọn món -->
    <div class="menu-section">
        <h2>🧋 MENU TRÀ SỮA</h2>
        <div class="menu-grid" id="menu-grid"></div>
    </div>

    <!-- Khu vực hóa đơn -->
    <div class="cart-section">
        <h2>🧾 HÓA ĐƠN TẠM TÍNH</h2>
        <div class="cart-items" id="cart-items">
            <p style="color: #9ca3af; text-align: center; margin-top: 50px;">Chưa có món nào được chọn</p>
        </div>
        <div class="cart-summary">
            <div class="summary-row">
                <span>Tổng số ly:</span>
                <span id="total-qty">0</span>
            </div>
            <div class="summary-row total-row">
                <span>TỔNG CỘNG:</span>
                <span id="total-price">0 đ</span>
            </div>
            <button class="btn-checkout" onclick="checkout()">THANH TOÁN & IN HÓA ĐƠN</button>
        </div>
    </div>

    <!-- Hộp thoại tùy chọn Size & Topping -->
    <div class="modal" id="option-modal">
        <div class="modal-content">
            <h3 id="modal-drink-name">Tên món</h3>
            <div class="option-group">
                <h4>Chọn Size:</h4>
                <label class="option-label"><input type="radio" name="size" value="M" data-price="0" checked> Size M (+0đ)</label>
                <label class="option-label"><input type="radio" name="size" value="L" data-price="5000"> Size L (+5.000đ)</label>
            </div>
            <div class="option-group">
                <h4>Chọn Topping:</h4>
                <label class="option-label"><input type="checkbox" class="topping" value="Trân châu đen" data-price="5000"> Trân châu đen (+5.000đ)</label>
                <label class="option-label"><input type="checkbox" class="topping" value="Trân châu trắng" data-price="6000"> Trân châu trắng (+6.000đ)</label>
                <label class="option-label"><input type="checkbox" class="topping" value="Pudding trứng" data-price="7000"> Pudding trứng (+7.000đ)</label>
                <label class="option-label"><input type="checkbox" class="topping" value="Kem Cheese" data-price="10000"> Kem Cheese (+10.000đ)</label>
            </div>
            <div class="option-group">
                <h4>Mức đường / đá:</h4>
                <select id="ice-sugar" style="width: 100%; padding: 8px; border-radius: 5px; border: 1px solid #ccc;">
                    <option value="100% đường, 100% đá">100% đường, 100% đá (Chuẩn)</option>
                    <option value="70% đường, 70% đá">70% đường, 70% đá</option>
                    <option value="50% đường, 50% đá">50% đường, 50% đá</option>
                    <option value="Không đường, ít đá">Không đường, ít đá</option>
                </select>
            </div>
            <div class="modal-actions">
                <button class="btn btn-cancel" onclick="closeModal()">Hủy</button>
                <button class="btn btn-add" onclick="confirmAddToCart()">Thêm vào đơn</button>
            </div>
        </div>
    </div>

    <script>
        // Dữ liệu thực đơn
        const menu = [
            { id: 1, name: "Trà Sữa Truyền Thống", price: 25000 },
            { id: 2, name: "Trà Sữa Trân Châu Đường Đen", price: 32000 },
            { id: 3, name: "Trà Sữa Matcha Nhật Bản", price: 35000 },
            { id: 4, name: "Trà Đào Cam Sả", price: 30000 },
            { id: 5, name: "Trà Vải Hoa Hồng", price: 30000 },
            { id: 6, name: "Hồng Trà Kem Cheese", price: 34000 },
            { id: 7, name: "Trà Sữa Oolong Nướng", price: 29000 },
            { id: 8, name: "Sữa Tươi Trân Châu Đường Đen", price: 35000 }
        ];

        let cart = [];
        let selectedDrink = null;

        // Định dạng tiền VNĐ
        const formatMoney = (amount) => amount.toLocaleString('vi-VN') + ' đ';

        // Hiển thị danh sách món
        function renderMenu() {
            const grid = document.getElementById('menu-grid');
            grid.innerHTML = menu.map(item => `
                <div class="drink-card" onclick="openModal(${item.id})">
                    <div class="drink-name">${item.name}</div>
                    <div class="drink-price">${formatMoney(item.price)}</div>
                </div>
            `).join('');
        }

        // Mở bảng chọn tùy chọn
        function openModal(id) {
            selectedDrink = menu.find(item => item.id === id);
            document.getElementById('modal-drink-name').innerText = selectedDrink.name;
            
            // Reset lựa chọn
            document.querySelector('input[name="size"][value="M"]').checked = true;
            document.querySelectorAll('.topping').forEach(cb => cb.checked = false);
            document.getElementById('ice-sugar').selectedIndex = 0;

            document.getElementById('option-modal').style.display = 'flex';
        }

        function closeModal() {
            document.getElementById('option-modal').style.display = 'none';
        }

        // Xác nhận thêm vào giỏ
        function confirmAddToCart() {
            const sizeEl = document.querySelector('input[name="size"]:checked');
            const size = sizeEl.value;
            const sizePrice = parseInt(sizeEl.dataset.price);

            const toppings = [];
            let toppingPrice = 0;
            document.querySelectorAll('.topping:checked').forEach(cb => {
                toppings.push(cb.value);
                toppingPrice += parseInt(cb.dataset.price);
            });

            const note = document.getElementById('ice-sugar').value;
            const unitPrice = selectedDrink.price + sizePrice + toppingPrice;

            // Tạo định danh duy nhất cho món kèm tùy chọn
            const itemKey = `${selectedDrink.id}-${size}-${toppings.join(',')}-${note}`;
            const existingItem = cart.find(item => item.key === itemKey);

            if (existingItem) {
                existingItem.qty += 1;
            } else {
                cart.push({
                    key: itemKey,
                    name: selectedDrink.name,
                    size: size,
                    toppings: toppings,
                    note: note,
                    unitPrice: unitPrice,
                    qty: 1
                });
            }

            closeModal();
            renderCart();
        }

        // Cập nhật giao diện giỏ hàng
        function renderCart() {
            const cartContainer = document.getElementById('cart-items');
            if (cart.length === 0) {
                cartContainer.innerHTML = '<p style="color: #9ca3af; text-align: center; margin-top: 50px;">Chưa có món nào được chọn</p>';
                document.getElementById('total-qty').innerText = '0';
                document.getElementById('total-price').innerText = '0 đ';
                return;
            }

            let totalQty = 0;
            let totalPrice = 0;

            cartContainer.innerHTML = cart.map((item, index) => {
                totalQty += item.qty;
                totalPrice += item.unitPrice * item.qty;
                const toppingText = item.toppings.length > 0 ? `+ ${item.toppings.join(', ')}` : 'Không topping';

                return `
                    <div class="cart-item">
                        <div class="item-info">
                            <div class="item-title">${item.name} (${item.size})</div>
                            <div class="item-desc">${toppingText} | ${item.note}</div>
                            <div style="color: #d97706; font-weight: bold; font-size: 13px; margin-top: 3px;">
                                ${formatMoney(item.unitPrice * item.qty)}
                            </div>
                        </div>
                        <div class="item-controls">
                            <button class="btn-qty" onclick="updateQty(${index}, -1)">-</button>
                            <span>${item.qty}</span>
                            <button class="btn-qty" onclick="updateQty(${index}, 1)">+</button>
                        </div>
                    </div>
                `;
            }).join('');

            document.getElementById('total-qty').innerText = totalQty;
            document.getElementById('total-price').innerText = formatMoney(totalPrice);
        }

        // Tăng/giảm số lượng
        function updateQty(index, change) {
            cart[index].qty += change;
            if (cart[index].qty <= 0) {
                cart.splice(index, 1);
            }
            renderCart();
        }

        // Thanh toán
        function checkout() {
            if (cart.length === 0) {
                alert("Vui lòng chọn ít nhất 1 món trước khi thanh toán!");
                return;
            }
            const total = document.getElementById('total-price').innerText;
            alert(`Thanh toán thành công!\nTổng tiền: ${total}\nĐang in hóa đơn...`);
            cart = [];
            renderCart();
        }

        // Khởi chạy
        renderMenu();
    </script>
</body>
</html>
