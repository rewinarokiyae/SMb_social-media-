# Deployment Guide - Social Media Analytics Dashboard

This dashboard is built to be deployed seamlessly on various cloud platforms.

## Local Setup
1. Clone the repository or download all files.
2. Ensure you have Python 3.8+ installed.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Generate the dataset:
   ```bash
   python data_generator.py
   ```
5. Run the app:
   ```bash
   streamlit run app.py
   ```

## ☁️ Deployment on Streamlit Cloud
1. Push your code to a GitHub repository.
2. Structure should be:
   ```
   /
   ├── app.py
   ├── pages/
   │   ├── 1_Overview.py
   │   ├── ...
   ├── requirements.txt
   ├── data_generator.py
   └── social_media_data.csv (Optional, script will handle it if integrated)
   ```
3. Go to [Streamlit Cloud](https://share.streamlit.io/).
4. Connect your repo and branch.
5. Set the Main file path to `app.py`.
6. Click **Deploy**.

## 🚀 Deployment on Render / Railway
1. **Render**: Create a "Web Service" and use the following:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
2. **Railway**: Similar to Render, define the `Procfile`:
   ```
   web: streamlit run app.py --server.port $PORT --server.address 0.0.0.0
   ```

## 📸 Capturing Screenshots
- **Streamlit Native**: Click the three dots (menu) in the top-right corner -> **"Settings"** or **"Print"** (browser default) for full page.
- **Manual**: Use `Win + Shift + S` (Windows) or `Cmd + Shift + 4` (Mac).
- **Export Charts**: Hover over any Plotly chart and click the **Camera Icon** 📷 to download as PNG.

---
**Developed by Antigravity** | *Professional Analytics Suite*
