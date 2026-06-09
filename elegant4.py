import streamlit as st
import pandas as pd

# --- 1. INITIALIZE DATA STRUCTURES (Session State) ---
# This ensures data is initialized as soon as the app starts to avoid AttributeErrors
if 'user_db' not in st.session_state:
    st.session_state.user_db = [] 

if 'product_db' not in st.session_state:
    # Initial Sample Data
    st.session_state.product_db = [
        {
            "id": 1, "name": "Teak Coffee Table", "category": "Furniture", 
            "style": "Vintage", "price": 45000, "stock": 5, 
            "location": "Moratuwa", "trader": "Saman Decor", 
            "image": "https://images.unsplash.com/photo-1533090161767-e6ffed986c88?w=500"
        },
        {
            "id": 2, "name": "Modern Pendant Light", "category": "Lighting", 
            "style": "Modern", "price": 12500, "stock": 2, 
            "location": "Colombo 07", "trader": "Bright Hub", 
            "image": "https://images.unsplash.com/photo-1513506003901-1e6a229e2d15?w=500"
        }
    ]

if 'order_db' not in st.session_state:
    st.session_state.order_db = []

# --- 2. OOP CONCEPTS (ITC 2370 Reference) ---

class User:
    def __init__(self, username, email, password, role):
        # Double underscores are used here for the constructor
        self.username = username
        self.email = email
        self.password = password
        self.role = role

class MarketplaceLogic:
    def register_user(self, username, email, password, role):
        # Check if email already exists in our list
        for u in st.session_state.user_db:
            if u.email == email:
                return False
        new_user = User(username, email, password, role)
        st.session_state.user_db.append(new_user)
        return True

    def login(self, email, password):
        for u in st.session_state.user_db:
            if u.email == email and u.password == password:
                return u
        return None

# Create the logic engine object
app_engine = MarketplaceLogic()

# --- 3. UI CONFIGURATION ---
st.set_page_config(page_title="StyleSync Sri Lanka", layout="wide")
st.title("🏙️ StyleSync: Home Decor Marketplace")

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_info = None

# --- 4. AUTHENTICATION (LOGIN & REGISTRATION) ---
if not st.session_state.logged_in:
    tab1, tab2 = st.tabs(["🔒 Login", "📝 Register"])
    
    with tab2:
        st.subheader("Create Account")
        reg_name = st.text_input("Full Name / Business Name")
        reg_email = st.text_input("Email Address")
        reg_pass = st.text_input("Create Password", type="password")
        reg_role = st.selectbox("Register as", ["Customer", "Trader"])
        if st.button("Sign Up"):
            if reg_name and reg_email and reg_pass:
                if app_engine.register_user(reg_name, reg_email, reg_pass, reg_role):
                    st.success("Account created successfully! Please Login.")
                else:
                    st.error("This email is already registered.")
            else:
                st.warning("Please fill all fields.")

    with tab1:
        st.subheader("Welcome Back")
        l_email = st.text_input("Email", key="login_email")
        l_pass = st.text_input("Password", type="password", key="login_pass")
        if st.button("Login"):
            user_obj = app_engine.login(l_email, l_pass)
            if user_obj:
                st.session_state.logged_in = True
                st.session_state.user_info = user_obj
                st.rerun()
            else:
                st.error("Invalid email or password.")

# --- 5. MAIN APP AREA ---
else:
    current_user = st.session_state.user_info
    st.sidebar.title(f"Welcome, {current_user.username}")
    st.sidebar.info(f"Role: {current_user.role}")
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    # --- TRADER INTERFACE ---
    if current_user.role == "Trader":
        menu = st.sidebar.radio("Trader Tools", ["Add New Product", "Manage Orders", "My Inventory"])
        
        if menu == "Add New Product":
            st.header("📤 List a New Product")
            with st.form("product_form", clear_on_submit=True):
                p_name = st.text_input("Product Name (e.g. Luxury Sofa)")
                p_cat = st.selectbox("Category", ["Furniture", "Decor", "Lighting", "Art"])
                p_style = st.selectbox("Style", ["Modern", "Vintage", "Minimalist", "Boho"])
                p_price = st.number_input("Price (LKR)", min_value=1)
                p_stock = st.number_input("Available Stock", min_value=0)
                p_loc = st.text_input("Showroom Address / City")
                p_img = st.text_input("Image URL (Direct link ending in .jpg or .png)")
                
                if st.form_submit_button("Publish Product"):
                    if p_name and p_img:
                        new_item = {
                            "id": len(st.session_state.product_db) + 1,
                            "name": p_name, "category": p_cat, "style": p_style, 
                            "price": p_price, "stock": p_stock, "location": p_loc,
                            "trader": current_user.username, "image": p_img
                        }
                        st.session_state.product_db.append(new_item)
                        st.success("Product added to marketplace!")
                    else:
                        st.error("Name and Image URL are required.")

        elif menu == "Manage Orders":
            st.header("📋 Orders from Customers")
            my_orders = [o for o in st.session_state.order_db if o['Trader'] == current_user.username]
            if my_orders:
                st.table(pd.DataFrame(my_orders))
            else:
                st.info("No orders received yet.")

        elif menu == "My Inventory":
            st.header("📦 Your Products")
            my_prods = [p for p in st.session_state.product_db if p['trader'] == current_user.username]
            if my_prods:
                st.dataframe(pd.DataFrame(my_prods), use_container_width=True)
            else:
                st.warning("You haven't added any products yet.")

    # --- CUSTOMER INTERFACE ---
    else:
        st.header("🏠 Shop Home Decor")
        
        # AI Poll Chatbot Section
        with st.expander("🤖 AI Style Finder (Poll)", expanded=False):
            st.write("Answer these questions to find your perfect match:")
            vibe = st.radio("What vibe do you want for your room?", ["Modern", "Vintage", "Minimalist"])
            max_p = st.slider("Max Budget (LKR)", 0, 500000, 100000)
            
            if st.button("Generate Recommendations"):
                recs = [p for p in st.session_state.product_db if p['style'] == vibe and p['price'] <= max_p]
                if recs:
                    st.write("### Recommended for You:")
                    for r in recs:
                        st.info(f"*{r['name']}* at {r['location']} - LKR {r['price']:,}")
                else:
                    st.warning("No products match your poll answers.")

        st.markdown("---")
        
        # Search functionality (Name or Location)
        search_query = st.text_input("🔍 Search by Product Name or Location (e.g. Colombo, Moratuwa)...")
        
        # Filter Logic
        display_list = st.session_state.product_db
        if search_query:
            display_list = [p for p in display_list if search_query.lower() in p['name'].lower() or search_query.lower() in p['location'].lower()]

        # Daraz-style Grid View
        if display_list:
            cols = st.columns(3)
            for idx, p in enumerate(display_list):
                with cols[idx % 3]:
                    with st.container(border=True):
                        st.image(p['image'], use_container_width=True)
                        st.subheader(p['name'])
                        st.write(f"💰 *LKR {p['price']:,}*")
                        st.write(f"📍 Location: *{p['location']}*")
                        st.write(f"👤 Seller: {p['trader']}")
                        st.write(f"📦 Stock: {p['stock']}")
                        
                        if st.button(f"Place Order", key=f"btn_{p['id']}"):
                            st.session_state.order_db.append({
                                "Customer": current_user.username,
                                "Product": p['name'],
                                "Trader": p['trader'],
                                "Status": "Pending"
                            })
                            st.success("Order placed! The trader will contact you.")
        else:
            st.write("No products found.")

    # --- FOOTER MARKETPLACE VIEW (Visible to all) ---
    st.markdown("---")
    st.subheader("🌐 Global StyleSync Marketplace")
    if st.session_state.product_db:
        st.dataframe(pd.DataFrame(st.session_state.product_db), use_container_width=True)