import streamlit as st
import time
import random
from datetime import datetime, timedelta

# --------------------
# Foodly - Full Food Delivery App (Single-file Streamlit)
# Copy this file as app.py and run: streamlit run app.py
# Dependencies: streamlit
# --------------------

st.set_page_config(page_title="Foodly - Food Delivery App", layout="centered")

# --------------------
# CSS / Styling
# --------------------
CUSTOM_CSS = '''
<style>
* { box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial; }
.header { background: linear-gradient(135deg, #ff6b35, #ff8e53); color: white; padding: 18px; border-radius: 10px; }
.logo { font-size: 28px; font-weight: 800; letter-spacing: 1px; }
.location { font-size: 13px; opacity: .95 }
.searchbox { background: white; padding: 10px 14px; border-radius: 25px; box-shadow: 0 6px 20px rgba(0,0,0,0.08); }
.section-title { font-size: 20px; font-weight: 700; margin-bottom: 12px; }
.category-box { background: white; padding: 18px; border-radius: 14px; text-align:center; box-shadow: 0 6px 20px rgba(0,0,0,0.04); }
.restaurant-card { background: white; padding: 12px; border-radius: 16px; box-shadow: 0 6px 20px rgba(0,0,0,0.05); }
.menu-item { background: white; padding: 12px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.04); }
.cart-badge { background: #ff6b35; color: white; padding: 6px 10px; border-radius: 20px; font-weight:700 }
.checkout-btn { background: linear-gradient(135deg, #56ab2f, #a8e063); color: white; padding: 12px 16px; border-radius: 12px; }
.small-muted { color: #666; font-size: 13px }
.order-track { background: linear-gradient(135deg, #e0f2f1, #b2dfdb); padding: 24px; border-radius: 10px }
</style>
'''

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# --------------------
# Mock data: Restaurants & Menus
# --------------------
RESTAURANTS = [
    {
        "id": "pizza_paradise",
        "name": "Pizza Paradise",
        "rating": 4.8,
        "time": "25-30 min",
        "price_level": "$$",
        "banner_emoji": "🍕",
        "offers": "50% OFF up to $10",
        "menu": [
            {"id": "margherita", "name": "Margherita Pizza", "price": 12.99, "desc": "Fresh mozzarella, tomato sauce, basil", "emoji": "🍕"},
            {"id": "pepperoni", "name": "Pepperoni Special", "price": 15.99, "desc": "Double pepperoni, extra cheese", "emoji": "🍕"},
            {"id": "veggie", "name": "Veggie Delight", "price": 13.99, "desc": "Bell peppers, olives, mushrooms, onions", "emoji": "🍕"},
            {"id": "coke", "name": "Coca Cola", "price": 2.99, "desc": "Chilled 500ml bottle", "emoji": "🥤"}
        ]
    },
    {
        "id": "burger_house",
        "name": "Burger House",
        "rating": 4.6,
        "time": "20-25 min",
        "price_level": "$",
        "banner_emoji": "🍔",
        "offers": "Free Delivery",
        "menu": [
            {"id": "crispy_burger", "name": "Crispy Burger", "price": 7.49, "desc": "Crispy patty, lettuce, cheddar", "emoji": "🍔"},
            {"id": "cheese_fries", "name": "Cheese Fries", "price": 3.99, "desc": "Loaded with cheese and herbs", "emoji": "🍟"}
        ]
    },
    {
        "id": "biryani_palace",
        "name": "Biryani Palace",
        "rating": 4.9,
        "time": "35-40 min",
        "price_level": "$$",
        "banner_emoji": "🍛",
        "offers": "40% OFF up to $8",
        "menu": [
            {"id": "chicken_biryani", "name": "Chicken Biryani", "price": 14.99, "desc": "Aromatic basmati with tender chicken", "emoji": "🍛"},
            {"id": "veg_biryani", "name": "Veg Biryani", "price": 11.99, "desc": "Mixed vegetables, saffron rice", "emoji": "🥘"}
        ]
    }
]

# --------------------
# Utilities: session state
# --------------------
if 'page' not in st.session_state:
    st.session_state['page'] = 'home'  # home, restaurant, item, cart, tracking
if 'selected_restaurant' not in st.session_state:
    st.session_state['selected_restaurant'] = None
if 'selected_item' not in st.session_state:
    st.session_state['selected_item'] = None
if 'cart' not in st.session_state:
    st.session_state['cart'] = []  # each item: {rest_id, id, name, price, qty, emoji}
if 'order' not in st.session_state:
    st.session_state['order'] = None

# --------------------
# Core functions
# --------------------

def navigate(page, restaurant_id=None, item_id=None):
    st.session_state['page'] = page
    st.session_state['selected_restaurant'] = restaurant_id
    st.session_state['selected_item'] = item_id


def find_restaurant_by_id(rid):
    for r in RESTAURANTS:
        if r['id'] == rid:
            return r
    return None


def find_menu_item(rest, item_id):
    for it in rest['menu']:
        if it['id'] == item_id:
            return it
    return None


def add_to_cart(rest_id, item):
    # item: dict with id, name, price, emoji
    for c in st.session_state['cart']:
        if c['rest_id'] == rest_id and c['id'] == item['id']:
            c['qty'] += 1
            return
    st.session_state['cart'].append({
        'rest_id': rest_id,
        'id': item['id'],
        'name': item['name'],
        'price': item['price'],
        'qty': 1,
        'emoji': item.get('emoji', '')
    })


def update_cart_quantity(index, change):
    if index < 0 or index >= len(st.session_state['cart']):
        return
    st.session_state['cart'][index]['qty'] = max(1, st.session_state['cart'][index]['qty'] + change)


def remove_cart_item(index):
    if index < 0 or index >= len(st.session_state['cart']):
        return
    st.session_state['cart'].pop(index)


def compute_totals():
    subtotal = sum(item['price'] * item['qty'] for item in st.session_state['cart'])
    tax = subtotal * 0.08
    delivery = 2.99 if subtotal > 0 else 0.0
    total = subtotal + tax + delivery
    return subtotal, tax, delivery, total


def place_order():
    # create a fake order id and ETA
    if not st.session_state['cart']:
        return None
    order_id = f"FD{random.randint(10000,99999)}"
    eta_minutes = random.randint(18, 45)
    placed_at = datetime.now()
    st.session_state['order'] = {
        'order_id': order_id,
        'placed_at': placed_at,
        'eta_minutes': eta_minutes,
        'status': 'Order Placed',
        'tracking': [
            ("Order Placed", placed_at),
            ("Preparing", placed_at + timedelta(minutes=3)),
            ("On the Way", placed_at + timedelta(minutes=10)),
            ("Delivered", placed_at + timedelta(minutes=eta_minutes))
        ]
    }
    st.session_state['cart'] = []
    navigate('tracking')
    return st.session_state['order']


# --------------------
# Layout: header + bottom nav emulation
# --------------------

with st.container():
    left, right = st.columns([3, 1])
    with left:
        st.markdown("<div class='header'><div style='display:flex; justify-content:space-between; align-items:center'><div><div class='logo'>FOODLY</div><div class='small-muted location'>📍 Brooklyn, NY</div></div></div></div>", unsafe_allow_html=True)
    with right:
        # Cart summary button
        total_items = sum(it['qty'] for it in st.session_state['cart'])
        if st.button(f"Cart ({total_items})"):
            navigate('cart')

st.markdown("---")

# --------------------
# PAGES
# --------------------

if st.session_state['page'] == 'home':
    # HOME SCREEN
    st.markdown("<div style='display:flex; justify-content:space-between; align-items:center'><div><h2 class='section-title'>Categories</h2></div></div>", unsafe_allow_html=True)
    cat_cols = st.columns(6)
    categories = [
        ("🍕", "Pizza"), ("🍔", "Burgers"), ("🍛", "Biryani"), ("🧁", "Desserts"), ("🥤", "Drinks"), ("🥗", "Healthy")
    ]
    for i, c in enumerate(categories):
        with cat_cols[i]:
            st.markdown(f"<div class='category-box'><div style='font-size:28px'>{c[0]}</div><div style='margin-top:8px'>{c[1]}</div></div>", unsafe_allow_html=True)

    st.markdown("<br>")
    st.markdown("<h2 class='section-title'>Featured Restaurants</h2>", unsafe_allow_html=True)

    for r in RESTAURANTS:
        cols = st.columns([1, 3, 1])
        with cols[0]:
            st.markdown(f"<div style='font-size:44px'>{r['banner_emoji']}</div>", unsafe_allow_html=True)
        with cols[1]:
            st.subheader(r['name'])
            st.markdown(f"<div class='small-muted'>⭐ {r['rating']} &nbsp;&nbsp; ⏱️ {r['time']} &nbsp;&nbsp; {r['price_level']}</div>", unsafe_allow_html=True)
            st.markdown(f"<div class='small-muted' style='margin-top:8px'>🎉 {r['offers']}</div>", unsafe_allow_html=True)
        with cols[2]:
            if st.button("View", key=f"view_{r['id']}"):
                navigate('restaurant', restaurant_id=r['id'])
        st.markdown("<br>")

elif st.session_state['page'] == 'restaurant':
    # RESTAURANT PAGE
    rest = find_restaurant_by_id(st.session_state['selected_restaurant'])
    if not rest:
        st.error("Restaurant not found")
        navigate('home')
    else:
        st.markdown(f"<div style='display:flex; gap:16px; align-items:center'><div style='font-size:64px'>{rest['banner_emoji']}</div><div><h2 style='margin:0'>{rest['name']}</h2><div class='small-muted'>⭐ {rest['rating']} &nbsp; • &nbsp; {rest['time']} &nbsp; • &nbsp; {rest['price_level']}</div></div></div>", unsafe_allow_html=True)
        st.markdown(f"<div style='margin-top:12px' class='small-muted'>🎉 {rest['offers']}</div>", unsafe_allow_html=True)
        st.markdown("<hr>")
        st.markdown("<h3 class='section-title'>Menu</h3>", unsafe_allow_html=True)

        for it in rest['menu']:
            cols = st.columns([1, 4, 1])
            with cols[0]:
                st.markdown(f"<div style='font-size:36px'>{it.get('emoji', '🍽️')}</div>", unsafe_allow_html=True)
            with cols[1]:
                st.markdown(f"<div class='menu-item'><b>{it['name']}</b><div class='small-muted'>{it['desc']}</div></div>", unsafe_allow_html=True)
            with cols[2]:
                st.markdown(f"<div style='text-align:right'><div style='font-weight:700; color:#ff6b35'>${it['price']:.2f}</div></div>", unsafe_allow_html=True)
                if st.button("ADD", key=f"add_{rest['id']}_{it['id']}"):
                    add_to_cart(rest['id'], it)
                    navigate('cart')
            st.markdown("<br>")

        if st.button("Back to Home"):
            navigate('home')

elif st.session_state['page'] == 'item':
    # ITEM DETAIL (Not heavily used in this simplified flow)
    rest = find_restaurant_by_id(st.session_state['selected_restaurant'])
    it = None
    if rest and st.session_state['selected_item']:
        it = find_menu_item(rest, st.session_state['selected_item'])
    if not it:
        st.error("Item not found")
        navigate('home')
    else:
        st.markdown(f"<div style='font-size:70px'>{it.get('emoji','🍽️')}</div>", unsafe_allow_html=True)
        st.header(it['name'])
        st.write(it['desc'])
        qty = st.number_input("Quantity", min_value=1, value=1, step=1)
        st.write(f"Price each: ${it['price']:.2f}")
        if st.button("Add to cart"):
            for _ in range(int(qty)):
                add_to_cart(rest['id'], it)
            navigate('cart')

elif st.session_state['page'] == 'cart':
    st.header("My Cart")
    if not st.session_state['cart']:
        st.info("Your cart is empty. Browse restaurants and add items.")
        if st.button("Back to Home"):
            navigate('home')
    else:
        for idx, c in enumerate(st.session_state['cart']):
            cols = st.columns([1, 3, 1])
            with cols[0]:
                st.markdown(f"<div style='font-size:36px'>{c.get('emoji','🍽️')}</div>", unsafe_allow_html=True)
            with cols[1]:
                st.write(f"**{c['name']}**")
                st.write(f"<div class='small-muted'>From: {find_restaurant_by_id(c['rest_id'])['name']}</div>", unsafe_allow_html=True)
            with cols[2]:
                st.write(f"${c['price'] * c['qty']:.2f}")
                if st.button("+", key=f"inc_{idx}"):
                    update_cart_quantity(idx, 1)
                if st.button("-", key=f"dec_{idx}"):
                    update_cart_quantity(idx, -1)
                if st.button("Remove", key=f"rm_{idx}"):
                    remove_cart_item(idx)
        st.markdown("---")
        subtotal, tax, delivery, total = compute_totals()
        st.write(f"**Item Total:** ${subtotal:.2f}")
        st.write(f"**Delivery Fee:** ${delivery:.2f}")
        st.write(f"**Taxes & Charges:** ${tax:.2f}")
        st.write(f"**To Pay:** ${total:.2f}")

        if st.button("Proceed to Checkout"):
            # For demo we skip payment and place order
            order = place_order()
            if order:
                st.success(f"Order placed! Order ID: {order['order_id']}")

        if st.button("Continue Shopping"):
            navigate('home')

elif st.session_state['page'] == 'tracking':
    st.header("Track Your Order")
    order = st.session_state['order']
    if not order:
        st.info("No active order. Place an order first.")
        if st.button("Back to Home"):
            navigate('home')
    else:
        st.markdown(f"<div class='order-track'><div style='display:flex; justify-content:space-between; align-items:center'><div><b>Order ID:</b> {order['order_id']}</div><div><b>Placed:</b> {order['placed_at'].strftime('%Y-%m-%d %H:%M:%S')}</div></div></div>", unsafe_allow_html=True)
        st.markdown("<br>")
        # show steps, mark active based on time
        now = datetime.now()
        for i, (title, target_time) in enumerate(order['tracking']):
            done = now >= target_time
            icon = '✓' if done else ('🛵' if i==2 else '⏳')
            st.write(f"**{icon} {title}** <span class='small-muted'> — expected {target_time.strftime('%H:%M')}</span>", unsafe_allow_html=True)
        st.markdown("<br>")
        st.write(f"Estimated delivery in ~ {order['eta_minutes']} minutes")

        if st.button("Back to Home"):
            navigate('home')

# --------------------
# Bottom navigation (simple)
# --------------------
st.markdown("---")
cols = st.columns(4)
with cols[0]:
    if st.button("🏠 Home"):
        navigate('home')
with cols[1]:
    if st.button("🍽️ Restaurants"):
        navigate('home')
with cols[2]:
    if st.button(f"🛒 Cart ({sum(it['qty'] for it in st.session_state['cart'])})"):
        navigate('cart')
with cols[3]:
    if st.button("📦 Orders"):
        if st.session_state['order']:
            navigate('tracking')
        else:
            st.info("You have no active orders")

# --------------------
# Footer
# --------------------
st.markdown("<hr>")
st.markdown("<div style='text-align:center; color:#888'>© 2025 Foodly • Demo app built with Streamlit</div>", unsafe_allow_html=True)
