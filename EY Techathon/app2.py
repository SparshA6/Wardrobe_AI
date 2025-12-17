import streamlit as st
import pandas as pd
import json
import time
import os

# --- 1. SETUP & CONFIGURATION ---
st.set_page_config(page_title="Neural Retail | AI Inventory Opt", layout="wide")

# MOCK MODE: Set to True to test UI without paying for OpenAI API
# Set to False and add your API Key to use real AI
MOCK_MODE = True 
OPENAI_API_KEY = "KEY GOES HERE"

# --- 2. DATABASE (CSV) MANAGEMENT ---
INVENTORY_FILE = "inventory.csv"

def init_inventory():
    """Creates a dummy inventory file if it doesn't exist."""
    if not os.path.exists(INVENTORY_FILE):
        data = {
            "id": [101, 102, 103, 104, 105],
            "item_name": ["Vintage Beige Chinos", "Midnight Navy Blazer", "Sunset Floral Dress", "Crisp White Linen Shirt", "Leather Biker Jacket"],
            "category": ["Bottom", "Outerwear", "Full Body", "Top", "Outerwear"],
            "stock": [52, 12, 5, 18, 8],  # Note: Chinos have HIGH stock (Overstock)
            "price": [1500, 4500, 2200, 1800, 5500],
            "tags": ["Casual, Earthy", "Formal, Dark", "Summer, Bright", "Formal, Breathable", "Edgy, Black"]
        }
        df = pd.DataFrame(data)
        df.to_csv(INVENTORY_FILE, index=False)

def get_inventory():
    return pd.read_csv(INVENTORY_FILE)

def update_stock(sku_id):
    """Decrements stock for a purchased item."""
    df = pd.read_csv(INVENTORY_FILE)
    # Check if stock > 0
    current_stock = df.loc[df['id'] == sku_id, 'stock'].values[0]
    if current_stock > 0:
        df.loc[df['id'] == sku_id, 'stock'] -= 1
        df.to_csv(INVENTORY_FILE, index=False)
        return True
    return False

# --- 3. THE AI AGENTS ---

def vision_agent(image_file):
    """Mock Vision Agent: Simulates scanning the image."""
    with st.spinner("👁️ Vision Agent: Scanning fabric textures and colors..."):
        time.sleep(1.5) # Simulate processing time
        # Hardcoded 'detection' for the demo story
        return [
            {"item": "Distressed Denim Jeans", "color": "Blue", "style": "Streetwear"},
            {"item": "Grey Hoodie", "color": "Grey", "style": "Casual"},
            {"item": "Canvas Sneakers", "color": "White", "style": "Casual"}
        ]

def sales_agent(wardrobe, inventory_df):
    """The Decision Maker."""
    with st.spinner("🧠 Sales Agent: Matching style & Checking inventory levels..."):
        time.sleep(1.5)
        
        # If MOCK_MODE is True, return a pre-scripted perfect response
        if MOCK_MODE:
            # Logic: Matches 'Blue Jeans' (Wardrobe) with 'White Linen Shirt' (Inventory)
            # OR matches with 'Beige Chinos' if we want to push stock.
            # Let's recommend the HIGH STOCK item (Chinos) to prove the business case.
            return {
                "recommended_sku_id": 101, # The Beige Chinos (Stock: 52)
                "reasoning": "User has 'Blue Denim'. Beige Chinos create a classic 'Old Money' contrast. Chinos are also Overstocked (52 units), prioritizing this over the Linen Shirt.",
                "message": "I noticed you have great Denim basics. To elevate your look from 'Casual' to 'Smart Casual', I recommend these Vintage Beige Chinos. They pair perfectly with your Grey Hoodie for a relaxed weekend vibe."
            }
        
        # REAL AI MODE
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        
        inventory_str = inventory_df.to_string()
        wardrobe_str = json.dumps(wardrobe)
        
        prompt = f"""
        User Wardrobe: {wardrobe_str}
        Store Inventory: {inventory_str}
        
        Recommend ONE item. 
        Rules: 
        1. Must match user style. 
        2. Prioritize items with stock > 40 (Overstock).
        3. Return JSON: {{"recommended_sku_id": <int>, "reasoning": "<txt>", "message": "<txt>"}}
        """
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "system", "content": "You are a Fashion Inventory AI. Output valid JSON only."}, 
                      {"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)

# --- 4. THE UI (Dark Mode Fashion Tech) ---

st.markdown("""
<style>
    .stApp { background-color: #0E1117; color: #FAFAFA; }
    .stButton>button { background-color: #238636; color: white; border-radius: 8px; width: 100%; border: none; padding: 12px; }
    .stButton>button:hover { background-color: #2EA043; }
    div[data-testid="stMetricValue"] { font-size: 2rem; color: #58A6FF; }
    .highlight-box { background-color: #161B22; padding: 20px; border-radius: 10px; border: 1px solid #30363D; margin-bottom: 20px; }
</style>
""", unsafe_allow_html=True)

# Initialize
init_inventory()
if 'wardrobe' not in st.session_state: st.session_state['wardrobe'] = None
if 'rec' not in st.session_state: st.session_state['rec'] = None

# Header
st.title("⚡ Neural Retail | The Behavior-to-Inventory Loop")
st.markdown("Team: **Neural Retail Collective** | *Live Prototype*")

col1, col2 = st.columns([1, 1.2])

# LEFT COLUMN: INPUT
with col1:
    st.markdown('<div class="highlight-box"><h3>1. Customer Wardrobe Scan</h3></div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader("Upload Closet Photo", type=['jpg', 'png'])
    
    # Pre-load demo button for speed
    if st.button("🚀 Load Demo Data (Fast Forward)"):
        st.session_state['wardrobe'] = vision_agent(None)
        
    if uploaded_file and st.button("Analyze Uploaded Photo"):
        st.session_state['wardrobe'] = vision_agent(uploaded_file)

    # Display Results
    if st.session_state['wardrobe']:
        st.success("Analysis Complete")
        st.write(" **Detected Items:**")
        tags = [f"{item['color']} {item['item']}" for item in st.session_state['wardrobe']]
        st.write(f"🏷️ `{'` `'.join(tags)}`")
        
        st.divider()
        if st.button("✨ Generate Agent Recommendation"):
            inv = get_inventory()
            st.session_state['rec'] = sales_agent(st.session_state['wardrobe'], inv)

# RIGHT COLUMN: OUTPUT & ACTION
with col2:
    st.markdown('<div class="highlight-box"><h3>2. Agent Logic & Execution</h3></div>', unsafe_allow_html=True)
    
    if st.session_state['rec']:
        rec = st.session_state['rec']
        inv_df = get_inventory()
        item = inv_df[inv_df['id'] == rec['recommended_sku_id']].iloc[0]
        
        # The Recommendation Card
        st.markdown(f"#### 🛍️ Recommended: {item['item_name']}")
        st.info(f"🗣️ **Stylist says:** {rec['message']}")
        st.caption(f"⚙️ **System Logic:** {rec['reasoning']}")
        
        m1, m2, m3 = st.columns(3)
        m1.metric("Price", f"₹{item['price']}")
        m2.metric("Your Loyalty", "Platinum")
        m3.metric("Live Stock", f"{item['stock']} units")
        
        # THE CLOSING LOOP
        if st.button(f"Buy Now (Update Inventory)"):
            success = update_stock(item['id'])
            if success:
                st.balloons()
                st.success(f"Transaction Complete! Stock for SKU #{item['id']} decremented.")
                time.sleep(1)
                st.rerun() # Refresh to show new stock
            else:
                st.error("Out of Stock!")
    
    # LIVE DB VIEW
    st.divider()
    st.markdown("### 📊 Backend: Live Inventory Feed")
    current_inv = get_inventory()
    
   # Highlight the recommended row if it exists
    def highlight_row(row):
        color = ''
        if st.session_state['rec'] and row['id'] == st.session_state['rec']['recommended_sku_id']:
            color = 'background-color: #1f4f26' # Green highlight for recommended
        elif row['stock'] > 40:
            color = 'background-color: #57460e' # Yellow for Overstock
        elif row['stock'] < 5:
            color = 'background-color: #571b1b' # Red for Low Stock
        
        # --- THE FIX IS HERE ---
        # We must multiply the color string by the number of columns
        # so Pandas knows to apply it to the whole row.
        return [color] * len(row)