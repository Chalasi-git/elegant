import streamlit as st
import pandas as pd

# --- 1. INITIALIZE DATA STRUCTURES (Session State) ---
if 'user_db' not in st.session_state:
    st.session_state.user_db = [] 

if 'product_db' not in st.session_state:
    # Sample Data with Sri Lankan Locations
    st.session_state.product_db = [
        {
            "id": 1, "name": "Teak Coffee Table", "category": "Furniture", 
            "style": "Vintage", "price": 45000, "stock": 5, 
            "location": "Moratuwa", "trader": "Saman Decor", 
            "image": "https://images.unsplash.com/photo-1533090161767-e6ffed986c88?w=200"
        },
        {
            "id": 2, "name": "Modern Pendant Light", "category": "Lighting", 
            "style": "Modern", "price": 12500, "stock": 2, 
            "location": "Colombo 07", "trader": "Bright Hub", 
            "image": "https://images.unsplash.com/photo-1513506003901-1e6a229e2d15?w=200"
        }
    ]

if 'order_db' not in st.session_state:
    st.session_state.order_db = []

# --- 2. OOP CONCEPTS ---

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
        new_user = User(username, email, password, role)
        st.session_state.user_db.append(new_user)
        return True

    def login(self, email, password):
        for u in st.session_state.user_db:
            if u.email == email and u.password == password: return u
        return None

app_engine = MarketplaceLogic()

# --- 3. UI CONFIGURATION ---
st.set_page_config(page_title="StyleSync Sri Lanka", layout="wide")
st.title("🏙️ StyleSync: Sri Lanka's Home Decor Marketplace")

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_info = None

# --- 4. LOGIN & REGISTRATION ---
if not st.session_state.logged_in:
    tab1, tab2 = st.tabs(["🔒 Login", "📝 Register"])
    
    with tab2:
        st.subheader("Create Account")
        reg_name = st.text_input("Full Name (or Business Name)")
        reg_email = st.text_input("Email")
        reg_pass = st.text_input("Password", type="password")
        reg_role = st.selectbox("Role", ["Customer", "Trader"])
        if st.button("Sign Up"):
            if app_engine.register_user(reg_name, reg_email, reg_pass, reg_role):
                st.success("Account created! Please Login.")
            else: st.error("Email already exists.")

    with tab1:
        st.subheader("Welcome Back")
        l_email = st.text_input("Email", key="l_email")
        l_pass = st.text_input("Password", type="password", key="l_pass")
        if st.button("Login"):
            user = app_engine.login(l_email, l_pass)
            if user:
                st.session_state.logged_in = True
                st.session_state.user_info = user
                st.rerun()
            else: st.error("Invalid credentials.")

# --- 5. MAIN APP ---
else:
    user = st.session_state.user_info
    st.sidebar.title(f"Hello, {user.username}")
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    # --- TRADER PANEL ---
    if user.role == "Trader":
        menu = st.sidebar.radio("Trader Menu", ["Add Product", "My Orders", "My Inventory"])
        
        if menu == "Add Product":
            st.header("📤 Add New Product")
            with st.form("product_form"):
                p_name = st.text_input("Product Name")
                p_cat = st.selectbox("Category", ["Furniture", "Decor", "Lighting", "Art"])
                p_style = st.selectbox("Style", ["Modern", "Vintage", "Minimalist", "Boho"])
                p_price = st.number_input("Price (LKR)", min_value=1)
                p_stock = st.number_input("Available Stock", min_value=0)
                p_loc = st.text_input("Showroom Location (e.g., Kandy, Moratuwa)")
                p_img = st.text_input("Product Image URL (Unsplash/Imgur)")
                if st.form_submit_button("Publish Product"):
                    new_item = {
                        "id": len(st.session_state.product_db) + 1,
                        "name": p_name, "category": p_cat, "style": p_style, 
                        "price": p_price, "stock": p_stock, "location": p_loc,
                        "trader": user.username, "image": p_img if p_img else "https://via.placeholder.com/200"
                    }
                    st.session_state.product_db.append(new_item)
                    st.success("Product listed!")

        elif menu == "My Orders":
            st.header("📋 Customer Orders")
            my_orders = [o for o in st.session_state.order_db if o['trader'] == user.username]
            if my_orders: st.table(pd.DataFrame(my_orders))
            else: st.info("No orders yet.")

        elif menu == "My Inventory":
            st.header("📦 My Products")
            my_prods = [p for p in st.session_state.product_db if p['trader'] == user.username]
            st.dataframe(pd.DataFrame(my_prods))

    # --- CUSTOMER PANEL ---
    else:
        st.header("🏠 Marketplace & AI Assistant")
        
        # AI Poll Chatbot
        with st.expander("🤖 AI Style Assistant (Find items in Sri Lanka)", expanded=True):
            col1, col2 = st.columns(2)
            with col1:
                vibe = st.radio("What's your vibe?", ["Modern", "Vintage", "Minimalist"])
                loc_search = st.text_input("Search by Location (e.g. Colombo)")
            with col2:
                budget = st.slider("Max Budget (LKR)", 0, 300000, 100000)
            
            if st.button("Find Matches"):
                results = [p for p in st.session_state.product_db if p['style'] == vibe and p['price'] <= budget]
                if loc_search:
                    results = [r for r in results if loc_search.lower() in r['location'].lower()]
                
                if results:
                    for r in results:
                        st.info(f"*{r['name']}* found in *{r['location']}* (LKR {r['price']:,})")
                else: st.warning("No matches found for your criteria.")

        st.markdown("---")
        
        # Search & Filters
        search = st.text_input("Search Marketplace by Name or Location...")
        
        # Displaying Products like Daraz
        filtered_db = st.session_state.product_db
        if search:
            filtered_db = [p for p in filtered_db if search.lower() in p['name'].lower() or search.lower() in p['location'].lower()]

        cols = st.columns(3)
        for idx, p in enumerate(filtered_db):
            with cols[idx % 3]:
                with st.container(border=True):
                    st.image(p['image'], use_container_width=True)
                    st.subheader(p['name'])
                    st.write(f"🏷️ *LKR {p['price']:,}*")
                    st.write(f"📍 Location: *{p['location']}*")
                    st.write(f"👤 Seller: {p['trader']}")
                    st.write(f"📦 Stock: {p['stock']}")
                    
                    if st.button(f"Place Order", key=f"buy_{p['id']}"):
                        st.session_state.order_db.append({
                            "Customer": user.username, "Product": p['name'], "Trader": p['trader']
                        })
                        st.success("Order request sent to trader!")