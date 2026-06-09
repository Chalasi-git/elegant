import streamlit as st
import pandas as pd

# --- 1. INITIALIZE DATA STRUCTURES ---
if 'user_db' not in st.session_state:
    st.session_state.user_db = [] 

if 'product_db' not in st.session_state:
    st.session_state.product_db = [
        {"id": 1, "name": "Teak Coffee Table", "category": "Furniture", "style": "Vintage", "price": 45000, "stock": 5, "location": "Moratuwa", "trader": "Saman Decor", "image": "https://images.unsplash.com/photo-1533090161767-e6ffed986c88?w=500"},
        {"id": 2, "name": "Modern Pendant Light", "category": "Lighting", "style": "Modern", "price": 12500, "stock": 2, "location": "Colombo 07", "trader": "Bright Hub", "image": "https://images.unsplash.com/photo-1513506003901-1e6a229e2d15?w=500"}
    ]

if 'order_db' not in st.session_state:
    st.session_state.order_db = [] 

if 'message_db' not in st.session_state:
    st.session_state.message_db = [] 

# --- 2. OOP LOGIC ---
class User:
    def __init__(self, username, email, password, role):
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

# --- 3. UI SETUP ---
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
                st.success("Account created! Switch to Login tab.")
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
        menu = st.sidebar.radio("Trader Menu", ["Add Product", "Manage Orders", "Inventory"])
        
        if menu == "Add Product":
            st.header("📤 Add Product")
            with st.form("p_form", clear_on_submit=True):
                p_name = st.text_input("Product Name")
                p_cat = st.selectbox("Category", ["Furniture", "Decor", "Lighting", "Art"])
                p_style = st.selectbox("Style", ["Modern", "Minimalist", "Luxury", "Traditional"])
                p_price = st.number_input("Price (LKR)", min_value=1)
                p_stock = st.number_input("Stock", min_value=1)
                p_loc = st.text_input("Shop Location")
                p_img = st.text_input("Image URL (.jpg/.png)")
                if st.form_submit_button("Post Product"):
                    st.session_state.product_db.append({"id": len(st.session_state.product_db)+1, "name": p_name, "category": p_cat, "style": p_style, "price": p_price, "stock": p_stock, "location": p_loc, "trader": user.username, "image": p_img})
                    st.success("Product added!")

        elif menu == "Manage Orders":
            st.header("📋 Orders & Customization")
            for idx, order in enumerate(st.session_state.order_db):
                if order['Trader'] == user.username:
                    with st.container(border=True):
                        st.subheader(f"Order: {order['Product']}")
                        st.write(f"Customer: {order['Customer']} | Status: *{order['Status']}*")
                        
                        new_status = st.selectbox("Update Progress", ["Pending", "Accepted", "Preparing", "Completed"], key=f"s_{idx}")
                        if st.button("Update Status", key=f"ub_{idx}"):
                            st.session_state.order_db[idx]['Status'] = new_status
                            st.rerun()

                        st.divider()
                        st.write("💬 Message Thread")
                        chat = [m for m in st.session_state.message_db if m['OrderID'] == idx]
                        for m in chat:
                            st.write(f"*{m['Sender']}:* {m['Message']}")
                            if m.get('Receipt'): st.image(m['Receipt'], caption="Customer Payment Receipt", width=300)
                        
                        t_msg = st.text_input("Reply to customer...", key=f"tm_{idx}")
                        if st.button("Send Message", key=f"tms_{idx}"):
                            st.session_state.message_db.append({"Sender": user.username, "OrderID": idx, "Message": t_msg})
                            st.rerun()

    # --- CUSTOMER INTERFACE ---
    else:
        menu = st.sidebar.radio("Customer Menu", ["Marketplace", "My Orders", "AI Assistant"])
        
        if menu == "AI Assistant":
            st.header("🤖 StyleSync AI Design Consultant")
            st.info("Let's define your dream home. Answer these smart questions:")
            
            with st.form("ai_poll"):
                c1, c2 = st.columns(2)
                with c1:
                    q_room = st.multiselect("Which areas do you want to design?", ["Living Room", "Bedroom", "Kitchen", "Workspace", "Study Corner"])
                    q_type = st.radio("Is this a new house or a renovation?", ["New House", "Renovation"])
                    q_style = st.selectbox("Preferred Interior Style?", ["Modern", "Minimal", "Luxury", "Traditional", "Scandinavian"])
                    q_feel = st.multiselect("How do you want the home to feel?", ["Cozy", "Elegant", "Bright", "Luxurious", "Simple"])
                with c2:
                    q_budget = st.selectbox("Estimated Budget Range?", ["Budget-friendly", "Mid-range", "Premium"])
                    q_people = st.number_input("How many people live in the home?", 1, 10)
                    q_room_imp = st.selectbox("Which room is most important to you?", ["Living Room", "Bedroom", "Kitchen"])
                    q_inspire = st.text_input("Which hotel, movie, or design inspires you most?")
                
                if st.form_submit_button("Generate AI Recommendations"):
                    st.success(f"Based on your preference for a {q_feel[0] if q_feel else 'beautiful'} {q_style} vibe, here are matches:")
                    recs = [p for p in st.session_state.product_db if p['style'].lower() == q_style.lower()]
                    for r in recs: st.info(f"✨ Found: {r['name']} at {r['location']} (LKR {r['price']:,})")

        elif menu == "My Orders":
            st.header("🛍️ My Orders")
            for idx, order in enumerate(st.session_state.order_db):
                if order['Customer'] == user.username:
                    with st.container(border=True):
                        st.write(f"*Item:* {order['Product']} | *Status:* {order['Status']}")
                        st.divider()
                        st.write("💬 Chat & Payment")
                        chat = [m for m in st.session_state.message_db if m['OrderID'] == idx]
                        for m in chat:
                            st.write(f"*{m['Sender']}:* {m['Message']}")
                            if m.get('Receipt'): st.image(m['Receipt'], caption="Uploaded Receipt", width=200)

                        c_msg = st.text_input("Message/Customization request...", key=f"cm_{idx}")
                        c_file = st.file_uploader("Attach Payment Receipt (Image)", type=['jpg', 'png', 'jpeg'], key=f"cf_{idx}")
                        if st.button("Send to Trader", key=f"cms_{idx}"):
                            st.session_state.message_db.append({"Sender": user.username, "OrderID": idx, "Message": c_msg, "Receipt": c_file})
                            st.rerun()

        elif menu == "Marketplace":
            st.header("🏠 Browse Marketplace")
            search = st.text_input("Search by Name or City...")
            prods = st.session_state.product_db
            if search: prods = [p for p in prods if search.lower() in p['name'].lower() or search.lower() in p['location'].lower()]
            
            cols = st.columns(3)
            for i, p in enumerate(prods):
                with cols[i % 3]:
                    with st.container(border=True):
                        st.image(p['image'], use_container_width=True)
                        st.subheader(p['name'])
                        st.write(f"LKR {p['price']:,} | 📍 {p['location']}")
                        if st.button("Place Order", key=f"b_{i}"):
                            st.session_state.order_db.append({"Customer": user.username, "Product": p['name'], "Trader": p['trader'], "Status": "Pending"})
                            st.success("Order request sent!")