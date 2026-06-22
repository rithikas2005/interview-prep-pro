# InterviewPrep Pro 🚀
An advanced, webcam-enabled, and AI-tutor interactive mock interview simulator and study planner platform. Built with Python, Flask, MySQL/SQLite, and Web Speech APIs.

---

## 🌟 Key Features

1. **AI Trial & Customizable Mock Interviews**
   * **Speech-to-Text (STT) Dictation**: Speak responses directly using the Web Speech API (`SpeechRecognition`).
   * **Vocalized Question Reading (TTS)**: The AI pronounces questions in a natural **female voice** (`SpeechSynthesis`).
   * **Aesthetic Evaluation Results**: Detailed question-by-question candidate analysis, suggested model answers, and qualitative coaching feedback.
   * **Pacing & Timer Controls**: Visual overlays show `Awaiting Answer` and remain paused until candidate submission, removing time pressure.

2. **Real-time AI Behavior & Gaze Auditing**
   * Mirrored webcam video player in the simulator and classroom.
   * Periodical posture checks and gaze contact tracking indicators to refine virtual presentation skills.

3. **Dynamic 30-Day Personalized Roadmaps**
   * Dynamic capability assessment based on a 5-question timed onboarding diagnostic quiz.
   * Automated syllabus generation matching **Beginner**, **Intermediate**, and **Advanced** profiles.
   * Locked week accordions and daily study blocks (e.g. 2 hours daily slot limit) pacing.

4. **Classroom Doubt Clearing Q&A**
   * Submit doubts about daily study topics.
   * Fully powered by interactive LLMs (supports **Local LLMs** like Ollama/LM Studio and **OpenRouter API**).
   * Fallback mock knowledge base for standard offline operation.
   * Text-to-Speech playback of tutor responses.

5. **Analytics & Performance Tracking**
   * Sleek double-pie-chart layout analyzing category strengths and completion percentages.
   * Logs historical scores directly to a local MySQL/SQLite database.
   * Gold-bordered completions PDF certificates generation.

---

## 📂 Project Architecture

```
interview_prep_pro/
│
├── app.py                     # Main Flask Application & Route Endpoints
├── config.py                  # Environment-driven App & Database Configuration
├── models.py                  # SQLAlchemy Database Schema Models (User, StudyPlan, etc.)
├── init_db.py                 # MySQL/SQLite Database Creation & Challenge Seeding
├── requirements.txt           # Python Package Dependencies
├── .gitignore                 # Exclusion Rules for Cache, Secret Keys, and Local Databases
│
├── static/                    # Front-end Assets
│   ├── css/style.css          # Main Style Tokens & Custom Color System
│   └── js/
│       ├── main.js            # Theme Toggle, Toasts, and Global TTS Female Voice Utilities
│       └── charts.js          # Analytics Pie Charts Rendering
│
├── templates/                 # Jinja2 HTML Layouts
│   ├── base.html              # Layout Framework with Referrer-safe Dynamic Back Nav
│   ├── mock_interview.html    # Timed Simulator & AI Evaluation Results Panel
│   ├── class_view.html        # Virtual Classroom with Webcam & Doubt Clearance
│   └── study_planner.html     # Roadmap Accordion & Syllabus timeline
│
├── utils/                     # Python Business Logic Helpers
│   ├── roadmap_gen.py         # 30-Day Syllabus Core Seeder
│   └── reports_gen.py         # PDF Certificates & Excel Reports Exporter
│
└── explainer.ipynb            # Interactive Code Walkthrough & LLM Adaptation Guide
```

---

## 🛠️ Getting Started

To get the platform running locally, consult the **[INSTALLATION.md](file:///C:/Users/rithi/.gemini/antigravity/scratch/interview_prep_pro/INSTALLATION.md)** guide.

---

## 🤖 LLM Capabilities & Extension

`InterviewPrep Pro` is built with a flexible API gateway supporting external AI integrations. You can choose to run doubts locally or hook them to cloud endpoints by updating the `.env` settings:

* **Mock Mode (Default)**: Uses built-in keyword mapping (requires no keys).
* **OpenRouter Mode**: Queries advanced cloud models (like Llama 3) via the OpenRouter API.
* **Local LLM Mode**: Queries local models running on your system via Ollama (`http://localhost:11434`) or LM Studio.

See **[INSTALLATION.md](file:///C:/Users/rithi/.gemini/antigravity/scratch/interview_prep_pro/INSTALLATION.md)** for variables configuration details.
