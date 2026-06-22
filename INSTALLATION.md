# Installation Guide 🛠️

Follow these step-by-step instructions to set up, configure, and launch `InterviewPrep Pro` on your local environment.

---

## 📋 Prerequisites

* **Python**: Version 3.8 to 3.12 is recommended.
* **MySQL Server**: (Optional) Required if you want to use the MySQL database backend. If MySQL is not detected or credentials are left empty, the application will automatically fall back to a local SQLite database file (`interview_prep.db`).
* **Git**: (Optional) For version control.

---

## ⚡ Step 1: Install Dependencies

Clone or download the project folder, open a terminal in the root directory, and run:

```bash
pip install -r requirements.txt
```

---

## ⚙️ Step 2: Configure Environment Variables

Create a file named `.env` in the root of the project directory and specify your configuration. Here is a template of available options:

```ini
# Flask Secret Key
SECRET_KEY=your-custom-secret-key-string

# Database Configuration (Leave blank/commented out to use SQLite automatically)
DB_USER=root
DB_PASSWORD=root
DB_HOST=127.0.0.1
DB_NAME=interview_prep_db

# LLM Integration Settings
# Options: 'mock' (offline fallback), 'openrouter' (cloud API), or 'local' (Ollama/LM Studio)
LLM_PROVIDER=mock

# Required only if LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=your_openrouter_api_key_here

# Required only if LLM_PROVIDER=local (Defaults to standard local Ollama chat endpoint)
LOCAL_LLM_URL=http://localhost:11434/api/chat

# Target model name (e.g. 'llama3' for local Ollama, or an OpenRouter model name)
LLM_MODEL=meta-llama/llama-3-8b-instruct:free
```

---

## 🗄️ Step 3: Initialize & Seed the Database

Run the database initialization script to create the schema and populate the programming challenges:

```bash
python init_db.py
```

* *Note: If you have configured MySQL, make sure your MySQL server is running before executing this script. The script will automatically create the database `interview_prep_db` if it does not exist.*

---

## 🚀 Step 4: Start the Server

Launch the Flask development server:

```bash
python app.py
```

Open your browser and navigate to **[http://localhost:5000](http://localhost:5000)** to start practicing.

---

## 🤖 LLM Configuration Guide

### 1. Using OpenRouter (Cloud AI)
1. Set `LLM_PROVIDER=openrouter`.
2. Generate an API Key at [https://openrouter.ai](https://openrouter.ai).
3. Set `OPENROUTER_API_KEY=your_api_key`.
4. (Optional) Choose a model by setting `LLM_MODEL` (e.g. `google/gemma-2-9b-it:free` or `meta-llama/llama-3-8b-instruct:free`).

### 2. Using Local LLM (Ollama)
1. Install **Ollama** on your computer from [https://ollama.com](https://ollama.com).
2. Download your model of choice (e.g. Llama 3):
   ```bash
   ollama run llama3
   ```
3. Set `LLM_PROVIDER=local`.
4. Set `LOCAL_LLM_URL=http://localhost:11434/api/chat`.
5. Set `LLM_MODEL=llama3` (or the name of your local model).
6. Run Ollama in the background, then launch `app.py`.
