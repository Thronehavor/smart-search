# 🧠 Smart Search — AI-Powered Text & Image Inventory Finder

An AI-driven multimodal search tool that enables users to find products using **natural text descriptions** or **uploaded images**.  
Powered by **OpenAI CLIP embeddings**, **FAISS vector search**, and **Streamlit** for an interactive user experience.

🔗 **Live Demo:** [Smart Search App](https://YOUR-USERNAME-smart-search.streamlit.app)

---

## 🚀 Features

- 💬 **Text-based Search** — Type descriptions like “blue men’s t-shirt with stripes” and get relevant results.
- 🖼️ **Image-based Search** — Upload an image of a product to find visually and semantically similar items.
- ⚡ **FAISS Vector Indexing** — Fast similarity search using high-dimensional embeddings.
- 🧠 **CLIP Model** — Uses SentenceTransformer (`clip-ViT-B-32`) to connect text and image understanding.
- 🎨 **Streamlit UI** — Responsive, user-friendly dashboard with filters for gender, category, and color.

---

## 🧰 Tech Stack

| Component | Technology |
|------------|-------------|
| **Frontend** | Streamlit |
| **Backend** | Python |
| **AI Model** | Sentence Transformers (CLIP) |
| **Vector Index** | FAISS (Facebook AI Similarity Search) |
| **Data Handling** | Pandas, NumPy |
| **Image Processing** | Pillow (PIL) |

---

## 📦 Installation & Setup (Run Locally)

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/smart-search.git
cd smart-search
