# Agricultural Text Classification Using Multi-Feature Dynamic Fusion and Machine Learning

An end-to-end, reproducible educational project that classifies agricultural sentences into Crop Disease, Fertilizer, Crop Management, Weather, Soil, Irrigation, or Pest Management.

The project provides a React application, authenticated FastAPI APIs, a PostgreSQL schema, a saved machine-learning pipeline, and optional multilingual voice transcription. A small synthetic demonstration dataset is included; it is not field-validated agronomic data.

## Problem statement and objectives

Agricultural observations and questions arrive as free text, which can be difficult to organize consistently. This project demonstrates a reproducible text-classification pipeline that assigns text to seven agricultural topics, compares multiple feature representations and classifiers, and exposes the results through authenticated APIs and a web interface.

The objectives are to use consistent preprocessing, combine word/character/statistical signals with train-only and sample-level weighting, evaluate without selecting on held-out test data, and retain user-scoped prediction history. The supplied small synthetic dataset is for education, not field advice.

## Abstract and introduction

This project presents an educational full-stack system for agricultural text classification. The ML pipeline converts short sentences into word-level TF-IDF, character-level TF-IDF, and statistical representations, then combines class predictions with validation-trained and input-specific confidence weights. A React interface connects to a FastAPI service, which persists authenticated predictions in PostgreSQL.

Single-feature classifiers provide reference results for the word, character, and statistical feature views. The project does not claim that its small synthetic corpus represents real-world agricultural data or that its categories diagnose crop problems.

## Existing and proposed systems

- **Baseline in this project:** single-feature classifiers provide reference results for one feature representation at a time.
- **Proposed system:** the classifier evaluates all feature views and dynamically weights their per-sentence probabilities; the application records predictions per user and presents live category counts and history.

## System architecture

```text
React + Vite + Tailwind + browser speech recognition
        │ Axios (/api through Vite proxy)
        ▼
FastAPI ── JWT / Argon2 ── faster-whisper (audio upload)
   ├── Prediction service ── saved scikit-learn feature/fusion model
   └── SQLAlchemy ── PostgreSQL (Alembic migrations)
                         ├── users
                         ├── agricultural_dataset
                         └── predictions (input type and class probabilities)
```

The React application and FastAPI backend use the same saved model artifact. Browser speech recognition support varies by browser and language. Uploaded audio is transcribed locally by faster-whisper and deleted after processing; only the recognized text and prediction are saved.

## Technology stack

- **Frontend:** React, Vite, JavaScript, Tailwind CSS, Axios, React Router, Lucide React, Recharts.
- **Backend:** Python, FastAPI, Pydantic, SQLAlchemy, Uvicorn, JWT.
- **Database:** PostgreSQL, SQLAlchemy ORM, Alembic.
- **Machine learning and speech:** pandas, NumPy, SciPy, scikit-learn, joblib, Matplotlib, Seaborn, faster-whisper.

## Project structure

```text
Agricultural_Text_Classification/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   ├── seed_dataset.py
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   ├── prediction.py
│   │   │   ├── history.py
│   │   │   ├── dashboard.py
│   │   │   └── voice.py
│   │   ├── speech/
│   │   │   └── speech_to_text.py
│   │   ├── services/
│   │   │   └── prediction_service.py
│   │   └── ml/
│   │       ├── preprocessing.py
│   │       ├── feature_extraction.py
│   │       ├── dynamic_fusion.py
│   │       ├── classifier.py
│   │       └── train_model.py
│   ├── migrations/
│   ├── alembic.ini
│   ├── requirements.txt
│   └── tests/
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/          # Includes voice recorder, audio uploader, charts, and reusable UI
│   │   ├── context/AuthContext.jsx
│   │   ├── pages/               # About, Dashboard, History, Home, Login, Prediction, Register, VoiceClassification
│   │   ├── services/api.js
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   └── vite.config.js
├── dataset/
│   └── agricultural_dataset.csv
├── database/
│   └── schema.sql
├── notebooks/
│   ├── 01_data_collection.ipynb
│   ├── 02_data_preprocessing.ipynb
│   ├── 03_feature_extraction.ipynb
│   ├── 04_dynamic_fusion.ipynb
│   ├── 05_model_training.ipynb
│   ├── 06_model_evaluation.ipynb
│   └── 07_prediction.ipynb
├── models/
│   └── agricultural_model.pkl       # created by training
├── results/
│   ├── confusion_matrix.png         # created by training
│   ├── model_comparison.png         # created by training
│   ├── performance_report.csv       # created by training
│   └── classification_report.csv    # created by training
├── agricultural_classifier.py       # compatibility facade for the modular ML pipeline
├── app.py                           # Streamlit application
├── run_project.py                   # training/evaluation entry point
├── .env.example                     # local configuration template; copy to .env
├── .gitignore
├── requirements.txt
└── README.md
```

The seven notebooks are a guided, sequential walkthrough. Reusable implementation lives in `agricultural_classifier.py`, so the notebooks, command-line workflow, and web application use exactly the same preprocessing, feature fusion, and model artifact.

## Modules, in order

### 1. Project setup

The project is separated into `frontend/`, `backend/`, `database/`, `dataset/`, `notebooks/`, `models/`, and `results/`. To create the directory skeleton from the parent folder in PowerShell:

```powershell
$project = "Agricultural_Text_Classification"
$directories = @(
  "frontend\public", "frontend\src\assets", "frontend\src\components",
  "frontend\src\pages", "frontend\src\services", "backend\app\routes",
  "backend\app\ml", "backend\app\services", "dataset", "notebooks",
  "models", "results", "database"
)
foreach ($directory in $directories) {
  New-Item -ItemType Directory -Force -Path (Join-Path $project $directory) | Out-Null
}
Set-Location $project
code .
```

In the project-root terminal, create the Python environment and install backend dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
Copy-Item .env.example .env
```

The repository already contains a Vite application and Tailwind configuration. After installing Node.js 20 LTS or newer, restart VS Code so the terminal refreshes `PATH`, then run `npm.cmd install` in `frontend/`; do not run a scaffolding command over this existing folder. In PowerShell, use `npm.cmd` if execution policy prevents running `npm.ps1`.

For a genuinely empty project folder, the frontend can be scaffolded with `npm create vite@latest frontend -- --template react`; then install the project dependencies and Tailwind configuration described in `frontend/package.json`. Do not run this command over the supplied frontend directory.

### 2. Data collection

`dataset/agricultural_dataset.csv` is a small, hand-curated, labeled demonstration dataset with 14 example sentences in each of seven categories (98 rows total). It is designed to make the project runnable without downloading external data. It is not a substitute for a larger, expert-reviewed production dataset.

The dataset is not represented as field-collected or independently validated real-world data. `backend/app/seed_dataset.py` reuses the shared loader to validate, normalize, remove empty/duplicate rows, and import examples. The import is idempotent: the `(text, category)` pair is unique, so rerunning it will not duplicate records.

### 3. Preprocessing

`preprocess_text` converts text to lowercase, removes punctuation and symbols, and collapses whitespace. The word-level TF-IDF vectorizer tokenizes the cleaned text and removes English stopwords before building unigram and bigram features. `load_dataset` rejects malformed data, removes rows with missing values, drops duplicate normalized text/label pairs, and checks that every class has enough examples. Deterministic cleaning and tokenization are reused during training and prediction.

### 4. Multi-feature extraction

- **Word TF-IDF:** stopword-filtered unigram and bigram importance, e.g. `yellow leaves` can be more informative than either word alone.
- **Character TF-IDF:** character n-grams (2–5 characters) can recognize spelling variants and word fragments, e.g. `fung` within `fungus` and `fungal`.
- **Statistical features:** character and word counts, mean word length, digit count, punctuation count, uppercase count, unique-word ratio, and long-word count (7+ characters). Raw text is retained for these signals while normalized text feeds TF-IDF.

TF-IDF vocabularies and the statistical scaler are fitted only to training text. At inference they only transform new text.

### 5. Dynamic feature fusion

`DynamicFeatureFusion` scores each feature block by macro F1 from stratified cross-validation on the training partition only. A temperature-scaled softmax converts those scores to positive base weights that sum to one. The final classifier fits one model per feature block. For each input, each block's base weight is multiplied by that block model's highest class probability, then normalized across blocks. The resulting per-sample weights combine the three class-probability vectors in a shared sorted class order. Vocabulary, scaling, base weights, and classifiers are fitted without the held-out test data. Confidence weighting can still over-weight a confidently incorrect block, so its outputs need independent calibration and larger evaluation data.

For feature view \(k\), let \(s_k\) be its mean training-only cross-validation macro F1 and \(T>0\) the temperature. Its base weight is
\[
w_k = \frac{\exp(s_k/T)}{\sum_j \exp(s_j/T)}.
\]
For sample \(i\), let \(p_{ik}(c)\) be view \(k\)'s probability for class \(c\), aligned to the shared sorted class list, and let \(q_{ik}=\max_c p_{ik}(c)\). The sample-level weight and fused probability are
\[
\alpha_{ik} = \frac{w_k q_{ik}}{\sum_j w_j q_{ij}}, \qquad
P_i(c) = \sum_k \alpha_{ik}p_{ik}(c).
\]
The predicted category is \(\arg\max_c P_i(c)\), and its fused probability is the displayed confidence. The implementation checks that all three feature blocks have the same number of rows and that their probability outputs share the same classes.

### 6. Model training and selection

The dataset is split reproducibly into a stratified training and held-out test partition (`random_state=42`). A validation partition inside the training data selects among Logistic Regression, linear SVM, Random Forest, and Multinomial Naive Bayes for the sample-level dynamic-fusion model. Single-feature classifiers are measured as baselines, not selected in place of the required fusion system. The selected per-feature estimators are refitted on all training examples. The test partition is kept out of model selection.

### 7. Evaluation

The held-out test set is used to report accuracy, macro precision, macro recall, macro F1, and training time for single-feature models, weighted feature concatenation, and dynamic probability fusion. Validation scores select the dynamic-fusion classifier; the test set is not used to learn feature weights or select the model. The selected model also gets a per-class classification report and confusion-matrix plot. These metrics are generated at runtime; no performance value is assumed or promised in advance.

### 8. Prediction system

`predict_text` validates and cleans one input, loads the saved model bundle, transforms the text with the fitted feature transformer, and returns the predicted class plus its probability. FastAPI loads the bundle once and returns a probability distribution over the model's class labels for both typed and transcribed text.

### Voice recognition

The voice page uses the browser Web Speech API when available for microphone input. Browser support and language availability vary; the interface does not assume all browsers support English, Hindi, or Telugu equally. When browser recognition is unavailable or produces no transcript, a microphone recording can be sent to the local faster-whisper service. Audio files can also be uploaded directly. The multilingual `base` Whisper model detects language automatically by default or accepts English (`en`), Hindi (`hi`), and Telugu (`te`). The model weights download on the first transcription and require network access once.

Audio uploads are limited to 15 MB, 120 seconds, and WAV, MP3, M4A, OGG, FLAC, or WebM. The API checks the actual audio container and duration, stores each file in a temporary location only while transcribing, and removes it afterward. The editable transcript is classified through the same prediction service as typed text. Raw recordings are not stored in the database.

### Using voice in the web app

1. Start the backend and frontend using the [full-stack instructions](#full-stack-local-execution), then open `http://127.0.0.1:5173`.
2. Create an account or sign in. Voice classification is available inside the signed-in workspace; opening `/app/voice` while signed out redirects to sign-in.
3. Open **Classify by voice**. Select automatic language detection, English, Hindi, or Telugu.
4. Choose **Start recording** and allow microphone access, or choose an audio file to upload. If the browser does not provide a transcript, the recorded clip is sent to the local faster-whisper service.
5. Review and edit the transcript, then select **Classify transcript**. The result includes a category, confidence, and class-probability distribution.

Browser speech-recognition support and audio handling vary by browser. The uploaded-audio fallback uses the configured local Whisper model. Its model weights download on the first transcription and require network access once.

## OpenAI chatbot

The signed-in **AI assistant** page uses OpenAI's official Python SDK and Responses API. Chat answers are stored separately from machine-learning predictions in the `chat_messages` table.

1. Create or copy an API key from the OpenAI API dashboard.
2. Add the key only to the backend `.env` file:

   ```dotenv
   OPENAI_API_KEY=your-real-api-key
   OPENAI_MODEL=gpt-4.1-mini
   ```

3. Restart FastAPI. Never place `OPENAI_API_KEY` in React code or `VITE_*` variables.
4. Open `http://127.0.0.1:5173/app/chat`, select a language, and ask about crops, fertilizer, soil, irrigation, pests, weather, or crop management.
5. Use the recording controls or upload an audio clip; the existing faster-whisper service transcribes voice questions before the chatbot request.

The configurable `OPENAI_MODEL` defaults to `gpt-4.1-mini`. Chat history is user-scoped, and **Clear chat** deletes only the signed-in user's chat rows. API errors are shown in the chat interface. Chat responses are general guidance and not field diagnoses.

## 9. FastAPI backend

The API provides registration/login, authenticated prediction, history, dashboard statistics, and health endpoints. Start it from the project root after migrating the database and training the model:

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn backend.app.main:app --reload
```

Interactive API documentation is available at `http://127.0.0.1:8000/docs`. All application data endpoints require a bearer token except registration, login, and health:

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Register a user and return an access token |
| POST | `/api/auth/login` | Verify credentials and return an access token |
| POST | `/api/predict` | Classify text and save the prediction for the signed-in user |
| POST | `/api/predict/text` | Classify typed text and save all class probabilities |
| POST | `/api/predict/voice` | Classify an edited voice transcript and save it as voice input |
| POST | `/api/voice/transcribe` | Transcribe an authenticated audio upload (`audio`, optional `language` fields) |
| GET | `/api/predictions` | Paginated history with optional `category` and `search` filters |
| GET | `/api/dashboard/stats` | Live counts by input type/category and recent predictions |
| GET | `/api/dashboard/performance` | Measured held-out evaluation metrics for the dashboard |
| GET | `/api/health` | Check API database connectivity and model-file presence |
| GET | `/` | API service information |

Prediction responses and history include both per-input `feature_weights` and training-time `base_feature_weights`. Set a private, random `JWT_SECRET_KEY` in `.env`; the example placeholder is deliberately rejected for signing. Passwords are stored as Argon2 hashes.

## 10. PostgreSQL database

The PostgreSQL schema is managed by Alembic and mirrored in SQLAlchemy models. The core tables are `users`, `agricultural_dataset`, and `predictions`. Prediction rows also serve as history, so a separate duplicate history table is not needed. Constraints enforce unique email, valid dataset categories, and confidence values from zero to one.

Install PostgreSQL and create the database `agricultural_ai_classification`. Copy `.env.example` to `.env` and set a local connection URL and private JWT secret. Whisper settings can be adjusted with `WHISPER_MODEL_SIZE`, `WHISPER_DEVICE`, and `WHISPER_COMPUTE_TYPE`. Then migrate and seed the dataset:

```powershell
psql -U postgres -c "CREATE DATABASE agricultural_ai_classification;"
python -m alembic -c backend/alembic.ini upgrade head
python -m backend.app.seed_dataset
```

The migration and seed command read `DATABASE_URL` from `.env`. To use another database or CSV, set `DATABASE_URL` in the environment and pass `--dataset path\to\data.csv`. PostgreSQL itself has not been exercised on this machine because PostgreSQL tools are not installed.

## 11. React frontend

Install Node.js 20 LTS or newer. In a second VS Code terminal, run:

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open the Vite URL (normally `http://127.0.0.1:5173`). The Vite development proxy forwards `/api` requests to `http://127.0.0.1:8000`; start the FastAPI backend in a separate terminal first. The production build was verified with Vite 6.4.6. It succeeds, with a warning that the main JavaScript chunk exceeds 500 kB.

## 12. Frontend-backend integration

The Axios client sends bearer tokens for protected API requests and converts backend validation/network errors into user-readable messages. Registration and login update the browser session; dashboard, prediction, and history pages load data from their corresponding API endpoints. Dashboard values are queried from saved prediction rows rather than hardcoded demonstration counts.

## 13. Security

- Passwords are hashed with Argon2; plaintext passwords and hashes are never included in API responses.
- JWTs expire, and protected endpoints validate the bearer token and resolve the associated user.
- Set `DATABASE_URL` and a private random `JWT_SECRET_KEY` in `.env`; `.env` is ignored by Git.
- Pydantic validates request fields, and SQLAlchemy binds database parameters.
- Prediction and history queries are scoped to the authenticated user. CORS allows the configured local frontend origins.
- `npm audit` reports no known dependency vulnerabilities after upgrading React Router to v7.18.7.

## 14. Testing and final verification

Run Python integration/unit tests from the project root:

```powershell
python -m unittest discover -s backend\tests -v
```

The tests cover password-protected API access, registration/login, prediction persistence, history/dashboard reads, data seeding, and sample-dependent fusion. They use isolated SQLite databases. The Vite production build also succeeds; PostgreSQL connectivity and migration still need verification on a machine with PostgreSQL installed.

### Postman API walkthrough

Start FastAPI, open Postman, and create requests with **Body → raw → JSON**:

1. Register with `POST http://127.0.0.1:8000/api/auth/register`:

   ```json
   {
     "name": "Demo Farmer",
     "email": "farmer@example.com",
     "password": "change-this-demo-password",
     "confirm_password": "change-this-demo-password"
   }
   ```

2. Alternatively, log in with `POST http://127.0.0.1:8000/api/auth/login` and JSON `{"email":"farmer@example.com","password":"change-this-demo-password"}`. Copy `access_token` from the response.
3. For protected requests, select **Authorization → Bearer Token** and paste the token. Send `POST http://127.0.0.1:8000/api/predict` with `{"text":"Yellow spots are spreading across my tomato leaves."}`.
4. Check `GET http://127.0.0.1:8000/api/predictions`, optionally with `?category=Crop%20Disease&search=tomato`, and `GET http://127.0.0.1:8000/api/dashboard/stats`.
5. Check `GET http://127.0.0.1:8000/api/health` for database and model-file status. An unavailable database returns an error rather than simulated success.

## Install and run in VS Code, Jupyter, or Colab

Use Python 3.10 or newer. From this project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python run_project.py
```

The training command creates `models/agricultural_model.pkl` and all files in `results/`. Run the app after training:

```powershell
streamlit run app.py
```

Open the notebooks in `notebooks/` and run each from top to bottom. They expect the project root as the current working directory (the setup cells also handle a `notebooks/` working directory). In Google Colab, upload the project directory or mount it, then install from `requirements.txt` before running the notebooks.

## Full-stack local execution

After installing Python 3.10+, PostgreSQL, and Node.js 20 LTS or newer, use the project root for the first terminal:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
Copy-Item .env.example .env
```

Set `DATABASE_URL` in `.env` to your PostgreSQL connection. The example uses the database name `agricultural_ai_classification`. Generate and write a private JWT signing key without printing it to the terminal:

```powershell
$secretBytes = New-Object byte[] 48
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
$rng.GetBytes($secretBytes)
$rng.Dispose()
$jwtSecret = [Convert]::ToBase64String($secretBytes).TrimEnd('=').Replace('+', '-').Replace('/', '_')
$envText = Get-Content .env -Raw
$envText = [regex]::Replace($envText, '(?m)^JWT_SECRET_KEY=.*$', ('JWT_SECRET_KEY=' + $jwtSecret))
Set-Content -LiteralPath .env -Value $envText -NoNewline -Encoding ascii
```

The `.env` file is ignored by Git; do not commit it. The placeholder key in `.env.example` is intentionally rejected by the API, so configure a real key before registering, logging in, or making authenticated requests. With the PostgreSQL service running, create the database, then migrate and seed it:

```powershell
psql -U postgres -c "CREATE DATABASE agricultural_ai_classification;"
python run_project.py
python -m alembic -c backend/alembic.ini upgrade head
python -m backend.app.seed_dataset
uvicorn backend.app.main:app --reload
```

Use a second VS Code terminal for the frontend:

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Then open `http://127.0.0.1:5173`. The development proxy forwards API requests to port 8000. Run the available automated tests from the project root with:

```powershell
python -m unittest discover -s backend\tests -v
```

### Current testing status

Backend API, authentication, prediction, history, dashboard, dataset seeding, and dynamic-fusion tests pass using temporary SQLite databases. Alembic migrations were checked against SQLite. The notebooks, Streamlit prediction interface, and Vite production build were executed. The frontend build has a large-chunk advisory; PostgreSQL connectivity remains unverified because PostgreSQL tools are unavailable.

`results/performance_report.csv` contains the metrics from the latest training run, including dynamic fusion, per-feature and concatenation baselines, plus training time. It is regenerated by `python run_project.py`. The dataset is small and synthetic, so the measured scores have high variance and must not be interpreted as expected field performance.

## Screenshots

Add screenshots of the home page, dashboard, prediction result, and history page after starting the full React/FastAPI/PostgreSQL stack.

## Future enhancements

- Replace the small demonstration corpus with a larger, reviewed, and independently sourced agricultural dataset.
- Calibrate confidence on a suitable validation corpus and test across regions, crops, and spelling variation.
- Add role-based access, refresh-token rotation, audit controls, and deployment secrets management.
- Add data import tooling, model version tracking, and deployment monitoring.
- Validate the PostgreSQL migration workflow on a machine with PostgreSQL installed and consider code-splitting the larger frontend bundle.

## Data and interpretation notes

- This intentionally compact dataset is for demonstrating a complete workflow, not for agronomic diagnosis or production deployment.
- Some example phrases may be ambiguous across categories. Evaluate a substantially larger, independently collected and expert-labeled dataset before relying on model outputs.
- Model confidence is a model-estimated probability, not a guarantee of correctness.
- A fixed random seed supports reproducibility, though library versions can cause small numerical differences.
