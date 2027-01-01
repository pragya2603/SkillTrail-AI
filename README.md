

# 🎓 SkillTrail AI

**Your Personal AI-Powered Learning Companion**

SkillTrail AI is an interactive learning platform built with Python and Streamlit. It helps students learn programming concepts, practice through quizzes, track their performance, identify weak areas and receive personalised learning guidance with the help of AI.

## ✨ Features

- **AI Tutor:** Learn concepts through an interactive AI-powered tutor.
- **Practice Quizzes:** Test your knowledge with interactive, topic-based quizzes.
- **Adaptive Quizzes:** Get practice questions based on your learning performance.
- **Learning Dashboard:** Track quiz scores, accuracy and overall progress.
- **Performance Analytics:** Visualise learning progress through charts and graphs.
- **Personalised Roadmap:** Follow a structured learning roadmap and track completed topics.
- **Mistake Analysis:** Review incorrect answers and identify topics that need improvement.
- **AI Recommendations:** Receive personalised suggestions for what to learn or revise next.
- **Learning History:** Access previously completed learning and quiz sessions.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| Google Gemini API | AI-powered tutoring and learning assistance |
| SQLite | Local database and progress storage |
| Pandas | Data handling and analytics |

## 📁 Project Structure

```text
SkillTrail-AI/
│
├── main.py              # Main Streamlit application
├── database.py          # Database operations
├── requirements.txt     # Project dependencies
├── .env                 # API key (not uploaded to GitHub)
├── .gitignore           # Files excluded from Git
└── skilltrail.db        # Local SQLite database (not uploaded)
```

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd SkillTrail-AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows:**
```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your Gemini API key

Create a `.env` file in the project folder:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your own API key.

**Important:** Never upload your API key or `.env` file to GitHub.

### 5. Run the application

```bash
streamlit run main.py
```

The application will open in your browser.

## 🧠 How It Works

1. The student enters the application and selects a learning topic.
2. They learn concepts using the AI Tutor and available learning material.
3. They attempt quizzes to test their understanding.
4. Quiz performance and mistakes are stored in the database.
5. Analytics help identify strengths and areas that need improvement.
6. AI-powered recommendations guide the student's next learning steps.

## 🔮 Future Scope

- Support for additional programming languages and subjects.
- More advanced adaptive learning algorithms.
- Persistent cloud database integration.
- Student profiles and improved personalisation.
- Additional interactive learning visualisations.

## 👩‍💻 Built With

Developed as a personal learning and portfolio project to explore Python development, AI integration, database management and interactive web application development.

