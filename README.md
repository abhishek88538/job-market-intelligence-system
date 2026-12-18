# 💼 Job Market Intelligence AI (Salary Predictor & NLP Skill Engine)

An end-to-end data engineering, Natural Language Processing (NLP), and Machine Learning web application & REST API for analyzing technology job market trends, extracting skills from unstructured descriptions/resumes, and predicting annual salaries.

---

## 🌟 Features

- **🎨 Modern Glassmorphism Web Interface**: Dark-mode aesthetic with real-time interactive feedback, glowing ambient gradients, and responsive layout.
- **🤖 ML Salary Predictor (`/predict`)**: Predicts annual Indian Rupee (₹ / INR) compensation using a trained Random Forest Regressor across job roles, experience levels, Indian & global tech hubs (including Bengaluru, Mumbai, Pune, Gurugram, Noida), and 30 multi-hot skill vectors, with experience progression breakdowns.
- **🎯 Resume & Skill Gap Analyzer (`/api/analyze-resume`)**: Extracts canonical technical & soft skills from resume text via regex entity boundaries and taxonomy normalization, benchmarking against target role demand.
- **📊 Market & NLP Skill Intelligence (`/api/stats`)**: Visualizes top demanded skills, salary benchmarks by role, and hiring volume by location across 3,500+ job postings.
- **📜 Session History Log**: Tracks recent salary predictions and resume analyses with timestamps and benchmarks.
- **📈 Optional Streamlit Analytics App**: Full interactive Plotly dashboard available via `streamlit_app.py`.

---

## 📊 Dataset & Model Performance

- **Dataset Size:** 3,500 job postings (`data/raw/raw_job_postings.csv` & `data/processed/processed_job_postings.csv`)
- **Feature Engineering:** `OneHotEncoder` on `job_title`, `location`, `experience_level` + top 30 NLP-extracted binary skill indicators
- **Model Architecture:** `RandomForestRegressor` (`n_estimators=100`, `max_depth=15`)
- **Evaluation Metrics (`models/metrics.json`):**
  - **$R^2$ Score:** `0.8236`
  - **MAE:** `₹3,39,698.98`
  - **RMSE:** `₹4,44,748.43`

---

## 🛠️ Tech Stack & Dependencies

- **Backend:** Python 3.10+, Flask, Joblib
- **Machine Learning & NLP:** `scikit-learn`, `pandas`, `numpy`, `nltk`, `beautifulsoup4`
- **Frontend UI:** HTML5, Vanilla CSS (Glassmorphic Theme), Vanilla JavaScript (ES6)
- **Analytics Dashboard (Optional):** `streamlit`, `plotly`

---

## 🚀 How to Run the Web Application

1. **Clone the Repository:**
   ```bash
   git clone https://github.com/abhishek88538/job-market-intelligence-system.git
   cd job-market-intelligence-system
   ```

2. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Generate Data & Train Model (Optional - Pre-trained artifacts provided):**
   ```bash
   python -m src.data_pipeline.generator
   python -m src.ml.train_salary_model
   ```

4. **Start the Flask Web Application:**
   ```bash
   python app.py
   ```

5. **Open in Browser:**
   Navigate to [http://127.0.0.1:5000](http://127.0.0.1:5000) in your web browser.

### Optional: Launch Streamlit Analytics Dashboard
```bash
streamlit run streamlit_app.py
```

---

## ☁️ Cloud Deployment

- **Render (`render.yaml`):** Connect this repository on Render for automatic deployment via `gunicorn`.
- **Railway / Heroku (`Procfile`):** Uses `web: gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120`.
- **Docker (`Dockerfile`):**
  ```bash
  docker build -t job-market-intelligence .
  docker run -p 5000:5000 job-market-intelligence
  ```

---

## 🧪 Running Unit Tests

```bash
pytest tests/ -v
```

---

## 📜 License

Distributed under the MIT License.
