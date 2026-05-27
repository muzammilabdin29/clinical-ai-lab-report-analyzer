# 🩺 Clinical AI — Smart Lab Report Analyzer

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=FastAPI&logoColor=white)](https://fastapi.tiangolo.com/)
[![Groq Llama 3.3](https://img.shields.io/badge/Groq%20Llama%203.3-orange?style=for-the-badge&logo=groq&logoColor=white)](https://groq.com/)
[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

An advanced, privacy-focused, and patient-centric AI assistant designed to simplify complex clinical lab reports. By leveraging **FastAPI**, **OCR (Tesseract)**, and **Groq Cloud (Llama 3.3 70B)**, this application transforms hard-to-read lab reports into clear, visual, and easy-to-understand health summaries, accompanied by an interactive chatbot for personalized health guidance.

---

## 📸 System Overview & Workflow

```mermaid
graph TD
    A[Patient Uploads PDF/Scanned Report] --> B{Has Extractable Text?}
    B -->|Yes| C[PyPDF2 Text Parsing]
    B -->|No / Image PDF| D[pypdfium2 + Tesseract OCR]
    C --> E[Groq Llama 3.3 AI Model]
    D --> E
    E --> F[Friendly Health Summary]
    E --> G[Structured JSON Lab Data]
    G --> H[Matplotlib Chart Generation]
    G --> I[Detailed Results Table]
    F --> J[ReportLab PDF Engine]
    H --> J
    I --> J
    J --> K[Downloadable PDF Health Report]
    E --> L[Interactive Patient AI Chatbot]
```

---

## ✨ Key Features

- **🔍 Dual-Engine Text Extraction**: Automatically extracts clinical data from standard digital PDFs or scanned documents/images using robust Optical Character Recognition (**Tesseract OCR** and **pypdfium2**).
- **🤖 Llama 3.3 AI Analysis**: Generates high-fidelity, highly reassuring, jargon-free health summaries written in simplified terms suitable for anyone to understand.
- **📊 Interactive Visualizations**: Uses **Matplotlib** to dynamically compile test results into helpful graphics, including overall health status pie charts and horizontal value bar charts highlighting abnormalities.
- **📋 Premium PDF Generation**: Generates comprehensive, beautiful, print-ready PDF health dossiers featuring structured tables, customized typography, graphs, and protective medical disclaimers using the **ReportLab** layout engine.
- **💬 Live AI Health Assistant**: Features an interactive conversational assistant allowing patients to securely ask follow-up questions regarding their specific test readings.
- **⚡ One-Click Local Deployment**: Includes an automatic setup script (`run.bat`) that provisions a virtual environment, installs all pip packages, boots the FastAPI server, and launches the UI in a browser window.

---

## 🛠️ Tech Stack & Dependencies

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend** | Vanilla HTML5, CSS3, JavaScript | Fast, interactive, modern Single-Page Application (SPA) UI |
| **Backend** | FastAPI, Uvicorn | High-performance, asynchronous REST API gateway |
| **LLM & AI** | Groq Cloud SDK, Llama-3.3-70b-versatile | State-of-the-art context-aware summarization & medical Q&A |
| **OCR & PDF** | PyPDF2, pypdfium2, Tesseract OCR, Pillow | Document ingestion, image contrast-enhancement, and text recognition |
| **Graphics** | Matplotlib | dynamic creation of laboratory metrics and status distribution charts |
| **Export Engine**| ReportLab | Generates a clean, customized multi-page medical PDF document |

---

## 🚀 Quick Start & Installation

### Prerequisites
1. **Python 3.8+** installed and added to your system environment variables.
2. **Tesseract OCR** (Required only for scanned report support):
   - **Windows**: Download and run the [Tesseract Installer](https://github.com/UB-Mannheim/tesseract/wiki). Ensure it is installed at `C:\Program Files\Tesseract-OCR\tesseract.exe` (or adjust the path on line 50 of `backend/app.py`).

### 1. Setup API Keys
1. Create a `.env` file in the root directory of the project.
2. Add your **Groq API Key**:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

### 2. Run the Application
The project includes a convenient Windows batch script that handles environment preparation, dependency installation, and server startup automatically.

Simply double-click the **`run.bat`** file in the root folder, or execute it via terminal:
```powershell
.\run.bat
```

**What the runner script does:**
1. Verifies local Python installation.
2. Automatically provisions a Python Virtual Environment (`venv/` inside `backend`).
3. Installs or upgrades all requirements (`requirements.txt`).
4. Starts the **FastAPI Backend Server** at `http://127.0.0.1:8080`.
5. Automatically opens **`index.html`** in your default web browser.

---

## 📁 Directory Structure

```text
├── backend/
│   ├── app.py             # FastAPI backend (OCR, Groq API, Matplotlib charts & ReportLab PDF generator)
│   ├── requirements.txt   # Python dependency list
│   └── venv/              # Autogenerated virtual environment (git-ignored)
├── index.html             # Premium single-page frontend application
├── run.bat                # Direct double-click script to install dependencies and run locally
├── .gitignore             # Configured to protect keys (.env) & prevent cache clutter
└── README.md              # Project Documentation
```

---

## ⚕️ Important Disclaimer

> [!IMPORTANT]
> **This software is for educational and informational purposes only.** It does not provide professional medical advice, diagnosis, or treatment. The summaries and visualizations generated by the AI are intended to help patients understand and organize clinical data, but should always be reviewed and verified by a licensed healthcare professional. Never ignore professional medical advice or delay seeking it because of something you have read or generated through this application.
