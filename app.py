import streamlit as st
import tempfile
from vision import analyze_wardrobe
from behavior import build_behavior_profile
from agent import sales_agent
from inventory import aggregate_inventory_signals

st.title("Vision-Based AI Fashion Agent")

uploaded_files = st.file_uploader(
    "Upload wardrobe images",
    type=["jpg", "png"],
    accept_multiple_files=True
)

inventory_mock = {
    "formal_trousers": 120,
    "casual_tops": 300,
    "dresses": 80
}

users = []

if uploaded_files:
    paths = []
    for file in uploaded_files:
        temp = tempfile.NamedTemporaryFile(delete=False)
        temp.write(file.read())
        paths.append(temp.name)

    wardrobe = analyze_wardrobe(paths)
    behavior = build_behavior_profile(wardrobe)

    st.subheader("Wardrobe Summary")
    st.json(wardrobe)

    st.subheader("Behavior Profile")
    st.json(behavior)

    users.append({"wardrobe": wardrobe, "behavior": behavior})
    st.subheader("AI Recommendations")
    result = sales_agent(wardrobe, behavior, inventory_mock)
    st.write(result)

    st.subheader("Inventory Signals")
    st.json(aggregate_inventory_signals(users))
