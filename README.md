# Student Performance Prediction Using Machine Learning

A modern, interactive educational web application built with **Python**, **Streamlit**, **Scikit-learn**, **Pandas**, **Plotly**, **SQLite**, and **ReportLab** to predict student academic performance, verify conceptual understanding via topic quizzes, visualize learning trends, and generate downloadable PDF evaluation reports.

---

## Features

1. **Machine Learning Grade Prediction**
   - Predicts final examination grades (`G3` out of 20) using a trained **Random Forest Regressor** (`model/student_model.pkl`).
   - Inputs: First Period Grade (`G1`), Second Period Grade (`G2`), Weekly Study Hours, Number of Absences, and Past Class Failures.
2. **Topic-Based Understanding Quiz**
   - Allows students to enter the topic studied and hours spent, followed by a 10-question formative quiz in **Mathematics** and **Science**.
   - Automatically evaluates conceptual understanding, reviews answers, and identifies weak topics.
3. **Weak Topic Identification & Personalized Study Suggestions**
   - Combines ML predictions, study patterns, attendance, and quiz results to generate actionable academic recommendations.
4. **Interactive Performance Dashboard**
   - Features metric cards (Average, Highest, Lowest Predicted Grade, Total Attempts, and Quiz Analytics).
   - Includes a three-line Plotly comparison chart (`Predicted Grade`, `G1`, `G2`) with a dashed target reference line at `15/20`.
5. **Persistent Performance History (SQLite)**
   - Stores prediction records and quiz attempts in a local SQLite database (`database/student_performance.db`).
6. **Downloadable PDF Student Reports**
   - Generates official formatted PDF evaluation reports with student details, ML predictions, quiz diagnostics, and personalized study plans.

---

## Project Structure

```text
├── app.py                     # Main Streamlit application
├── db_manager.py              # SQLite database persistence layer
├── pdf_generator.py           # ReportLab PDF report generator
├── train_model.py             # ML training & evaluation script (Linear Regression, Decision Tree, Random Forest)
├── requirements.txt           # Python dependencies
├── assets/
│   └── hero_illustration.svg  # Homepage vector illustration
├── model/
│   └── student_model.pkl      # Trained Random Forest model
└── student/
    ├── student-mat.csv        # UCI Student Performance dataset (Mathematics)
    └── student-por.csv        # UCI Student Performance dataset (Portuguese)
```

---

## Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/rohansharmacs05-droid/student-performance-analysis.git
cd student-performance-analysis
```

### 2. Create a virtual environment & install dependencies
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
# source venv/bin/activate

pip install -r requirements.txt
```

### 3. (Optional) Retrain the ML model
```bash
python train_model.py
```

### 4. Run the Streamlit app
```bash
streamlit run app.py
```

---

## Academic Project Details

- **Institution:** Vidyavardhaka College of Engineering (VVCE), Mysuru
- **Project Guide:** Prof. Rashmi K
- **Team Members:**
  - PrithviSingh L Rathod (`4VV24CI129`)
  - PruthviRaj G (`4VV24CI131`)
  - Rohan Sharma C S (`4VV24CI142`)
- **Sustainable Development Goal:** SDG 4 – Quality Education
