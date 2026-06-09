import streamlit as st
import pandas as pd

# --- 1. INITIALIZE DATA STRUCTURES (Session State) ---
# Ensuring all lists exist to prevent AttributeErrors
if 'user_db' not in st.session_state:
    st.session_state.user_db = [] 

if 'product_db' not in st.session_state:
    # Default samples
    st.session_state.product_db = [
        {"id": 1, "name": "Teak Coffee Table", "category": "Furniture", "style": "Vintage", "price": 45000, "stock": 5, "location": "Moratuwa", "trader": "Saman Decor", "image": "https://images.unsplash.com/photo-1533090161767-e6ffed986c88?w=500"},
        {"id": 2, "name": "Modern Pendant Light", "category": "Lighting", "style": "Modern", "price": 12500, "stock": 2, "location": "Colombo 07", "trader": "Bright Hub", "image": "https://images.unsplash.com/photo-1513506003901-1e6a229e2d15?w=500"}
    ]

if 'order_db' not in st.session_state:
    st.session_state.order_db = [] #

if 'message_db' not in st.session_state:
    st.session_state.message_db = [] 

# --- 2. OOP CONCEPTS ---
class User:
    def __init__(self, username, email, password, role):
        # Correct _init_ syntax
        self.username = username
        self.email = email
        self.password = password
        self.role = role

class MarketplaceLogic:
    def register_user(self, username, email, password, role):
        for u in st.session_state.user_db:
            if u.email == email: return False
        st.session_state.user_db.append(User(username, email, password, role))
        return True

    def login(self, email, password):
        for u in st.session_state.user_db:
            if u.email == email and u.password == password: return u
        return None

app_engine = MarketplaceLogic()

# --- 3. UI CONFIGURATION ---
st.set_page_config(page_title="StyleSync Sri Lanka", layout="wide")
st.title("🏙️ StyleSync: Home Decor Marketplace")

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_info = None

# --- 4. AUTHENTICATION ---
if not st.session_state.logged_in:
    tab1, tab2 = st.tabs(["🔒 Login", "📝 Register"])
    with tab2:
        reg_name = st.text_input("Full Name")
        reg_email = st.text_input("Email")
        reg_pass = st.text_input("Password", type="password")
        reg_role = st.selectbox("Role", ["Customer", "Trader"])
        if st.button("Sign Up"):
            if app_engine.register_user(reg_name, reg_email, reg_pass, reg_role):
                st.success("Account created! Please switch to Login tab.")
    with tab1:
        l_email = st.text_input("Email", key="l_email")
        l_pass = st.text_input("Password", type="password", key="l_pass")
        if st.button("Login"):
            user = app_engine.login(l_email, l_pass)
            if user:
                st.session_state.logged_in = True
                st.session_state.user_info = user
                st.rerun()

# --- 5. MAIN APP AREA ---
else:
    user = st.session_state.user_info
    st.sidebar.title(f"Hello, {user.username}")
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    # --- TRADER INTERFACE ---
    if user.role == "Trader":
        menu = st.sidebar.radio("Trader Menu", ["Add Product", "Manage Orders", "My Inventory"])
        
        if menu == "Add Product":
            st.header("📤 Add Product to Marketplace")
            with st.form("add_product_form", clear_on_submit=True):
                p_name = st.text_input("Product Name")
                p_cat = st.selectbox("Category", ["Furniture", "Decor", "Lighting", "Art"])
                p_style = st.selectbox("Style", ["Modern", "Vintage", "Minimalist", "Boho"])
                p_price = st.number_input("Price (LKR)", min_value=1)
                p_stock = st.number_input("Stock Amount", min_value=1)
                p_loc = st.text_input("Showroom/Shop Location (Sri Lanka)")
                p_img = st.text_input("Image URL (Direct link ending in .jpg/.png)")
                
                if st.form_submit_button("Post Product"):
                    new_item = {
                        "id": len(st.session_state.product_db) + 1,
                        "name": p_name, "category": p_cat, "style": p_style, 
                        "price": p_price, "stock": p_stock, "location": p_loc,
                        "trader": user.username, "image": p_img
                    }
                    st.session_state.product_db.append(new_item)
                    st.success("Product successfully added!")

        elif menu == "Manage Orders":
            st.header("📋 Orders & Customization")
            for idx, order in enumerate(st.session_state.order_db):
                if order['Trader'] == user.username:
                    with st.container(border=True):
                        st.write(f"*Order ID {idx}: {order['Product']}* (Customer: {order['Customer']})")
                        # Trader can update order status
                        new_status = st.selectbox("Order Status", ["Pending", "Accepted", "Preparing", "Ready"], key=f"s_{idx}")
                        if st.button("Update Status", key=f"ub_{idx}"):
                            st.session_state.order_db[idx]['Status'] = new_status
                            st.rerun()

                        # Chat with Customer
                        st.divider()
                        st.write("💬 Messages for this order:")
                        chat = [m for m in st.session_state.message_db if m['OrderID'] == idx]
                        for m in chat: st.write(f"*{m['Sender']}:* {m['Message']}")
                        
                        msg = st.text_input("Reply to customer...", key=f"m_{idx}")
                        if st.button("Send Message", key=f"msb_{idx}"):
                            st.session_state.message_db.append({"Sender": user.username, "OrderID": idx, "Message": msg})
                            st.rerun()

        elif menu == "My Inventory":
            st.header("📦 Current Stock")
            my_prods = [p for p in st.session_state.product_db if p['trader'] == user.username]
            st.table(my_prods)

    # --- CUSTOMER INTERFACE ---
    else:
        menu = st.sidebar.radio("Customer Menu", ["Marketplace", "My Orders", "AI Assistant"])
        
        if menu == "AI Assistant":
            st.header("🤖 StyleSync AI Assistant")
            st.write("Answer these questions to find your vibe!")
            vibe = st.radio("What vibe do you want?", ["Modern", "Vintage", "Minimalist"])
            max_p = st.slider("Budget (LKR)", 0, 500000, 100000)
            
            if st.button("Find Matches"):
                # RAG Logic Simulation
                recs = [p for p in st.session_state.product_db if p['style'] == vibe and p['price'] <= max_p]
                if recs:
                    for r in recs: st.info(f"✨ Recommendation: *{r['name']}* in {r['location']} (LKR {r['price']:,})")
                else: st.warning("No matches found in our current marketplace.")

        elif menu == "My Orders":
            st.header("🛍️ My Orders")
            for idx, order in enumerate(st.session_state.order_db):
                if order['Customer'] == user.username:
                    with st.container(border=True):
                        st.write(f"*Item:* {order['Product']} | *Status:* {order['Status']}")
                        
                        # Chat with Trader
                        st.divider()
                        chat = [m for m in st.session_state.message_db if m['OrderID'] == idx]
                        for m in chat: st.write(f"*{m['Sender']}:* {m['Message']}")
                        
                        c_msg = st.text_input("Ask for customization...", key=f"cm_{idx}")
                        if st.button("Send to Trader", key=f"cmsb_{idx}"):
                            st.session_state.message_db.append({"Sender": user.username, "OrderID": idx, "Message": c_msg})
                            st.rerun()

        elif menu == "Marketplace":
            st.header("🏠 Shop by Style & Location")
            search = st.text_input("Search (e.g. Sofa, Moratuwa, Colombo)")
            
            # Grid display
            prods = st.session_state.product_db
            if search:
                prods = [p for p in prods if search.lower() in p['name'].lower() or search.lower() in p['location'].lower()]

            cols = st.columns(3)
            for i, p in enumerate(prods):
                with cols[i % 3]:
                    with st.container(border=True):
                        st.image(p['image'], use_container_width=True) # Daraz-style view
                        st.subheader(p['name'])
                        st.write(f"💰 LKR {p['price']:,}")
                        st.write(f"📍 {p['location']}")
                        st.write(f"👤 Trader: {p['trader']}")
                        if st.button("Place Order", key=f"buy_{i}"):
                            st.session_state.order_db.append({"Customer": user.username, "Product": p['name'], "Trader": p['trader'], "Status": "Pending"})
                            st.success("Order request sent!")