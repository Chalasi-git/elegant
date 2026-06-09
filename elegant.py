import streamlit as st
import pandas as pd

# --- 1. GLOBAL DATA INITIALIZATION (Session State) ---
# App එක මුලින්ම පටන් ගන්නා විට දත්ත ගබඩා කිරීමට අවශ්‍ය Lists සාදා ගැනීම
if 'user_db' not in st.session_state:
    st.session_state.user_db = [] # Users ගබඩා කිරීමට

if 'product_db' not in st.session_state:
    # ආරම්භයේදී පවතින සාම්පල භාණ්ඩ කිහිපයක්
    st.session_state.product_db = [
        {"id": 1, "name": "Classic Oak Table", "category": "Furniture", "style": "Vintage", "price": 45000, "trader": "SamanDecor"},
        {"id": 2, "name": "Modern Floor Lamp", "category": "Lighting", "style": "Modern", "price": 8500, "trader": "BrightHub"}
    ]

# --- 2. OOP CONCEPTS (ITC 2370 Syllabus References) ---

class User:
    """පරිශීලක තොරතුරු කළමනාකරණය සඳහා Class එකක්"""
    def __init__(self, username, email, password, role):
        self.username = username
        self.email = email
        self.password = password
        self.role = role

class MarketplaceLogic:
    """ව්‍යාපාරික තර්කනය (Business Logic) සඳහා Class එකක්"""
    
    def register_user(self, username, email, password, role):
        # දැනට සිටින පරිශීලකයන් පරීක්ෂා කිරීම (Data Structure: List Search)
        for u in st.session_state.user_db:
            if u.email == email:
                return False
        # අලුත් User Object එකක් සාදා එක් කිරීම
        new_user = User(username, email, password, role)
        st.session_state.user_db.append(new_user)
        return True

    def login(self, email, password):
        for u in st.session_state.user_db:
            if u.email == email and u.password == password:
                return u
        return None

# Logic Object එකක් සාදා ගැනීම
app_engine = MarketplaceLogic()

# --- 3. UI SETUP ---
st.set_page_config(page_title="StyleSync AI Marketplace", layout="wide")
st.title("🎨 StyleSync AI: Home Decor Hub")

# Login තත්ත්වය පරීක්ෂා කිරීම
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_info = None

# --- 4. AUTHENTICATION (LOGIN & REGISTRATION) ---
if not st.session_state.logged_in:
    tab1, tab2 = st.tabs(["🔒 Login", "📝 Register"])
    
    with tab2:
        st.subheader("Create Your Account")
        reg_name = st.text_input("Full Name")
        reg_email = st.text_input("Email Address", key="reg_email")
        reg_pass = st.text_input("Create Password", type="password", key="reg_pass")
        reg_role = st.selectbox("I want to...", ["Customer", "Trader"])
        
        if st.button("Sign Up"):
            if reg_name and reg_email and reg_pass:
                if app_engine.register_user(reg_name, reg_email, reg_pass, reg_role):
                    st.success("ගිණුම සාර්ථකව සාදන ලදී! කරුණාකර දැන් Login වන්න.")
                else:
                    st.error("මෙම Email එක දැනටමත් භාවිතයේ පවතී.")
            else:
                st.warning("කරුණාකර සියලු විස්තර සම්පූර්ණ කරන්න.")

    with tab1:
        st.subheader("Login to StyleSync")
        log_email = st.text_input("Email Address", key="log_email")
        log_pass = st.text_input("Password", type="password", key="log_pass")
        
        if st.button("Login"):
            user = app_engine.login(log_email, log_pass)
            if user:
                st.session_state.logged_in = True
                st.session_state.user_info = user
                st.rerun()
            else:
                st.error("වැරදි Email එකක් හෝ Password එකක්.")

# --- 5. MAIN APPLICATION (LOGGED IN) ---
else:
    user = st.session_state.user_info
    st.sidebar.title(f"Hello, {user.username}!")
    st.sidebar.write(f"Logged in as: *{user.role}*")
    
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    # --- TRADER VIEW ---
    if user.role == "Trader":
        st.header("🏪 Trader Dashboard")
        st.info("මෙහිදී ඔබට විකිණීමට ඇති භාණ්ඩ ඇතුළත් කළ හැක.")
        
        with st.form("add_product_form", clear_on_submit=True):
            p_name = st.text_input("Product Name")
            p_cat = st.selectbox("Category", ["Furniture", "Decor", "Lighting", "Art"])
            p_style = st.selectbox("Style Vibe", ["Modern", "Vintage", "Minimalist", "Boho"])
            p_price = st.number_input("Price (LKR)", min_value=1)
            
            if st.form_submit_button("List Item to Marketplace"):
                if p_name:
                    new_id = len(st.session_state.product_db) + 1
                    # Data Structure: Dictionary භාවිතා කර භාණ්ඩය ගබඩා කිරීම
                    new_item = {
                        "id": new_id, "name": p_name, "category": p_cat, 
                        "style": p_style, "price": p_price, "trader": user.username
                    }
                    st.session_state.product_db.append(new_item)
                    st.success(f"'{p_name}' සාර්ථකව Marketplace එකට එක් කළා!")

    # --- CUSTOMER VIEW ---
    else:
        st.header("🏠 Customer Lounge")
        
        # AI Chatbot Poll Section
        st.subheader("🤖 StyleSync AI Assistant")
        st.markdown("> මට උදවු කරන්න ඔබේ නිවසට ගැලපෙනම දේ සොයා ගන්න!")
        
        with st.container(border=True):
            q1 = st.radio("ඔබේ කාමරය සඳහා ඔබ බලාපොරොත්තු වන පෙනුම (Vibe) කුමක්ද?", 
                          ["Modern & Clean", "Classic & Vintage", "Simple & Minimalist"])
            q2 = st.multiselect("ඔබ වැඩිපුරම කැමති කුමන වර්ගයේ භාණ්ඩ වලටද?", 
                               ["Furniture", "Decor", "Lighting", "Art"])
            budget = st.slider("ඔබේ උපරිම අයවැය (LKR)?", 0, 250000, 100000)
            
            if st.button("Show AI Recommendations"):
                # Simple RAG / Matching Logic
                style_map = {"Modern & Clean": "Modern", "Classic & Vintage": "Vintage", "Simple & Minimalist": "Minimalist"}
                target_style = style_map[q1]
                
                # Filter Products (Data Handling)
                recommendations = [
                    item for item in st.session_state.product_db 
                    if item['price'] <= budget and item['style'] == target_style
                ]
                
                if q2:
                    recommendations = [item for item in recommendations if item['category'] in q2]

                if recommendations:
                    st.write("### ✨ AI විසින් ඔබ වෙනුවෙන්ම තෝරාගත් භාණ්ඩ:")
                    cols = st.columns(3)
                    for idx, item in enumerate(recommendations):
                        with cols[idx % 3]:
                            with st.container(border=True):
                                st.write(f"*{item['name']}*")
                                st.write(f"Style: {item['style']} | Price: {item['price']:,}")
                                st.write(f"Sold by: {item['trader']}")
                                st.button("View Product", key=f"reco_{item['id']}")
                else:
                    st.warning("සමාවන්න, ඔබ පැවසූ දේට ගැලපෙන භාණ්ඩයක් දැනට Marketplace එකේ නැත.")

    # --- SHARED MARKETPLACE (Visible to Everyone) ---
    st.markdown("---")
    st.subheader("🌐 Public Marketplace")
    if st.session_state.product_db:
        df = pd.DataFrame(st.session_state.product_db)
        # Display as a professional table
        st.dataframe(df.drop(columns=['id']), use_container_width=True)
    else:
        st.write("වෙළඳපොළේ දැනට භාණ්ඩ කිසිවක් නැත.")