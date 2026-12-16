# 🦉 MLingo – Intelligent Learning Analytics Platform

An intelligent learning analytics platform powered by Machine Learning, designed to help understand student performance, identify academic risk patterns, and support personalized learning.

## 📌 Project Overview

MLingo combines machine learning-based student risk prediction with an interactive learning environment. It provides student performance insights, personalized academic recommendations, model evaluation, and structured Machine Learning learning modules.

The platform also includes user authentication and persistent, account-specific learning progress.

## ✨ Key Features

### 📊 Student Analytics
- Explore student performance and academic risk patterns.
- Visualize high-risk, medium-risk, and low-risk student distributions.
- Analyze student performance using interactive charts and filters.

### 👤 Student Profiles
- View individual student predictions and risk classifications.
- Explore feature-based explanations.
- Generate personalized academic recommendations.

### 🦉 Owl Tutor
- Provides rule-based, personalized learning recommendations.
- Generates weekly study plans.
- Supports students who may need additional academic assistance.

### 🧠 Model Insights
- Explore machine learning model performance.
- View evaluation metrics and confusion matrix.
- Understand feature importance and risk thresholds.

### 📚 Learning Zone
- Nine structured Machine Learning lessons.
- Forty-five multiple-choice questions.
- Interactive quizzes and lesson completion tracking.
- XP points, learning streaks, badges, and daily challenges.
- Persistent, user-specific learning progress.

### 🔐 User Authentication
- Account registration and login.
- Secure password hashing using PBKDF2-SHA256.
- SQLite-based user and progress storage.
- Separate learning progress for individual accounts.

## 🛠️ Technologies Used

- Python
- Streamlit
- Pandas
- NumPy
- Plotly
- Scikit-learn
- XGBoost
- SHAP
- SQLite
- Joblib

## 📸 Application Screenshots

Screenshots of the MLingo application are included below.

### 1. Homepage
![MLingo Homepage](screenshots/homepage.png)

### 2. Login and Registration
![Login Page](screenshots/login.png)

### 3. Student Analytics
![Student Analytics](screenshots/student_analytics.png)

### 4. Student Profiles
![Student Profiles](screenshots/student_profiles.png)

### 5. Owl Tutor
![Owl Tutor](screenshots/owl_tutor.png)

### 6. Model Insights
![Model Insights](screenshots/model_insights.png)

### 7. Learning Zone
![Learning Zone](screenshots/learning_zone.png)

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/MLingo.git
cd MLingo
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

Windows:
```bash
venv\Scripts\activate
```

Linux/macOS:
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🗂️ Project Structure

```text
MLingo/
├── app.py
├── auth.py
├── database.py
├── requirements.txt
├── README.md
├── dashboard_data.csv
├── models/
├── pages/
└── screenshots/
```

## 🔒 Data and Privacy

- User accounts and learning progress are stored locally using SQLite.
- The local user database is excluded from the public repository.
- Only synthetic or appropriately anonymized student data should be shared.
- Passwords are stored as salted PBKDF2-SHA256 hashes.

## 🎯 Project Objective

The objective of MLingo is to combine predictive learning analytics with an interactive educational platform, helping students understand their learning progress and access structured academic support.

---

**MLingo | Learn smarter. Grow stronger. 🦉**
