import streamlit as st
from PIL import Image
from search_api import search_text, search_image
import os

# === Page setup ===
st.set_page_config(layout="wide", page_title="🧠 Smart Search — Text & Image for Inventory")

# === Define absolute paths ===
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
IMG_DIR = os.path.join(DATA_DIR, "images")
DEFAULT_IMG = os.path.join(IMG_DIR, "no_image.jpg")

# === Quick debug check ===
st.write("📂 Base Directory:", BASE_DIR)
st.write("🧩 Image Directory:", IMG_DIR)
st.write("✅ Exists:", os.path.exists(IMG_DIR))

# === Title ===
st.markdown(
    """
    <h1 style='text-align: center; color: #ff4b4b;'>🧠 Smart Search — Text & Image for Inventory</h1>
    <p style='text-align: center; color: gray;'>
        Search your inventory using natural text or an image — powered by CLIP + FAISS.
    </p>
    """,
    unsafe_allow_html=True
)

# === Sidebar Filters ===
st.sidebar.header("🔍 Filters")
gender_filter = st.sidebar.selectbox("Gender", ["All", "Men", "Women"])
category_filter = st.sidebar.selectbox(
    "Category", ["All", "Apparel", "Accessories", "Footwear", "Personal Care"]
)
color_filter = st.sidebar.text_input("Color (optional)", "")

# === Tabs ===
tab1, tab2 = st.tabs(["💬 Text Search", "🖼️ Image Search"])


# === Helper for flexible filter matching ===
def matches(value, pattern):
    """Case-insensitive substring match."""
    return pattern.lower() in str(value).lower().strip()


# === Helper: find image safely ===
def find_image(pid):
    """Find image by ID with any common extension."""
    for ext in [".jpg", ".jpeg", ".png"]:
        img_path = os.path.join(IMG_DIR, f"{pid}{ext}")
        if os.path.exists(img_path):
            return img_path
    return None


# === Helper: Render product info ===
def render_product_card(r):
    """Render a single product result safely."""
    product_name = r.get("productDisplayName", "Unknown Product")
    article = r.get("articleType", "N/A")
    color = r.get("baseColour", "N/A")
    gender = r.get("gender", "N/A")
    category = r.get("masterCategory", "N/A")
    score = r.get("score", 0)

    st.markdown(
        f"""
        **{product_name}**  
        <span style='color: gray;'>{article} — {color}</span>  
        <br>👕 {gender} | 🏷️ {category}  
        <br>⭐ Similarity: <span style='color: #20df60; font-weight: bold;'>{score:.3f}</span>
        """,
        unsafe_allow_html=True,
    )
    st.divider()


# === Text Search Tab ===
with tab1:
    q = st.text_input("Describe the product (e.g., 'blue shirt with pocket')", "")
    k = st.slider("Number of results", 1, 15, 6)

    if st.button("🔎 Search Text") and q.strip():
        results = search_text(q, k=k)

        st.markdown(
            f"🔎 **Filters:** Gender = `{gender_filter}`, Category = `{category_filter}`, Color = `{color_filter or 'Any'}`"
        )

        filtered = results
        if gender_filter != "All":
            filtered = [r for r in filtered if matches(r.get("gender", ""), gender_filter)]
        if category_filter != "All":
            filtered = [r for r in filtered if matches(r.get("masterCategory", ""), category_filter)]
        if color_filter.strip():
            filtered = [r for r in filtered if matches(r.get("baseColour", ""), color_filter)]

        if not filtered:
            st.warning("No exact matches — showing top semantic results instead.")
            filtered = results

        st.markdown(f"### 🧾 Showing {len(filtered)} results for: `{q}`")
        cols = st.columns(3)

        for i, r in enumerate(filtered):
            with cols[i % 3]:
                img_path = find_image(r["id"])
                if not img_path:
                    img_path = DEFAULT_IMG if os.path.exists(DEFAULT_IMG) else None

                st.text(f"🧩 Looking for: {img_path} | Exists: {os.path.exists(img_path)}")

                if img_path:
                    st.image(img_path, width=180)
                else:
                    st.warning(f"⚠️ Image not found for ID: {r['id']}")

                render_product_card(r)


# === Image Search Tab ===
with tab2:
    uploaded = st.file_uploader(
        "Upload an image (e.g., competitor product photo)", type=["jpg", "jpeg", "png"]
    )
    k = st.slider("Number of results", 1, 15, 6, key="img_k")

    if uploaded is not None:
        img = Image.open(uploaded).convert("RGB")
        st.image(img, caption="📸 Your Uploaded Image", width=250)

        if st.button("🔎 Search by Image"):
            results = search_image(img, k=k)
            if not results:
                st.warning("No results found.")
            else:
                st.markdown("### 🧾 Similar items found:")
                cols = st.columns(3)
                for i, r in enumerate(results):
                    with cols[i % 3]:
                        img_path = find_image(r["id"])
                        if not img_path:
                            img_path = DEFAULT_IMG if os.path.exists(DEFAULT_IMG) else None

                        st.text(f"🧩 Looking for: {img_path} | Exists: {os.path.exists(img_path)}")

                        if img_path:
                            st.image(img_path, use_container_width=True, caption=r.get("productDisplayName", ""))
                        else:
                            st.warning(f"⚠️ Image not found for ID: {r['id']}")

                        render_product_card(r)
