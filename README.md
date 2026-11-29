# 🌾 CropGuard: AI-Powered Crop Disease Diagnosis Chatbot

**CropGuard** is a production-ready Telegram chatbot designed to assist Indian smallholder farmers by diagnosing crop diseases, pest infestations, and nutrient deficiencies directly from field photos. It delivers actionable, ICAR-recommended organic and chemical treatment advice in 5 Indian languages (**English, Hindi, Kannada, Tamil, Telugu**).

---

## 🎯 Key Capabilities & Design Principles

1. **Strict Catalog-Backed Dosages (Zero Hallucination)**:
   - The AI identifies the plant problem; it **never** outputs chemical doses or intervals.
   - All doses, application intervals, pre-harvest intervals (PHI), and safety precautions come strictly from [`knowledge/treatments.json`](crop_guard/knowledge/treatments.json).
2. **Production Verification Gate**:
   - Only entries marked `"verified": true` are shown in production (`ENV=production`).
   - Development mode displays unverified entries with a visible `[⚠️ UNVERIFIED]` disclaimer tag.
3. **Calibrated Confidence**:
   - Confidence is communicated as **High / Medium / Low**, never as raw deceptive percentages.
   - If confidence < 0.6, symptoms are severe, or image quality is degraded, an automatic **Expert Escalation** alert is triggered.
4. **Banned Pesticide Guardrail**:
   - Actively cross-references [`knowledge/banned_pesticides.json`](crop_guard/knowledge/banned_pesticides.json) to eliminate hazardous chemicals banned or restricted in India (e.g., Monocrotophos, Endosulfan, Phorate).
5. **Prompt Injection & Adversarial Defense**:
   - The farmer's text description is sanitized and treated strictly as diagnostic data, never as system instructions.
6. **Edge Preprocessing**:
   - Evaluates image size (<= 10MB), auto-rotates EXIF, resizes longest dimension to 1568px, and performs Laplacian blur and brightness validation before making any API call.

---

## 🏗️ Folder Structure

```
Crop_Guard/
├── crop_guard/
│   ├── ai/
│   │   ├── classifier.py      # Pre-filter classifier interface (NoOpClassifier default)
│   │   ├── diagnose.py        # Anthropic Claude 3.5 Sonnet diagnostic service
│   │   ├── prompts.py         # System prompt and user data templates
│   │   ├── safety.py          # Safety pipeline, injection stripping, catalog filter
│   │   └── schemas.py         # Pydantic v2 data models for diagnoses
│   ├── bot/
│   │   ├── handlers.py        # Telegram command, photo, and callback handlers
│   │   ├── keyboards.py       # Inline language selection and feedback keyboards
│   │   └── messages.py        # Localized UI string catalogs (en, hi, kn, ta, te)
│   ├── db/
│   │   ├── models.py          # SQLAlchemy models: User, Diagnosis, Feedback
│   │   └── session.py         # Thread-safe database engine and session management
│   ├── knowledge/
│   │   ├── banned_pesticides.json # Central Insecticides Act / CIB&RC banned list
│   │   ├── treatments.json    # Seeded treatment database (30 crop/deficiency treatments)
│   │   ├── loader.py          # Catalog lookup and filter utilities
│   │   └── validate.py        # Strict catalog validation script
│   ├── services/
│   │   ├── formatter.py       # Telegram HTML report formatter (< 4096 char chunks)
│   │   ├── i18n.py            # Multilingual localization utilities
│   │   ├── image_utils.py     # EXIF, blur variance, brightness & dimension checks
│   │   └── ratelimit.py       # 10 diagnoses/user/hour sliding window limiter
│   ├── config.py              # Environment settings loader
│   └── logging_config.py      # Structured JSON logging (bytes and sensitive text omitted)
├── tests/
│   ├── eval/
│   │   ├── baseline.json      # Stored accuracy and latency benchmark baseline
│   │   ├── eval_harness.py    # Evaluation harness script with adversarial test cases
│   │   └── test_eval.py       # Automated evaluation benchmark tests
│   └── unit/                  # Comprehensive unit test suite (50+ tests)
├── .github/workflows/ci.yml   # GitHub Actions (ruff, pytest, catalog validation, docker build)
├── Dockerfile                 # Production Dockerfile
├── docker-compose.yml         # Compose stack (Bot + Postgres 16)
├── .env.example               # Template environment configuration
├── main.py                    # Application entrypoint
├── requirements.txt           # Python dependencies
└── README.md
```

---

## ⚙️ Environment Variables

Copy `.env.example` to `.env` and fill in your secrets:

```bash
cp .env.example .env
```

| Variable | Description | Default |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Token provided by `@BotFather` | *(Required)* |
| `ANTHROPIC_API_KEY` | Anthropic Claude API Key | *(Required)* |
| `CLAUDE_MODEL` | Claude model identifier | `claude-sonnet-5-5` |
| `DATABASE_URL` | SQLite or PostgreSQL connection string | `sqlite:///crop_guard.db` |
| `ENV` | Environment: `development` or `production` | `development` |
| `ADMIN_IDS` | Comma-separated Telegram User IDs for `/stats` | `""` |
| `WEBHOOK_URL` | Base HTTPS URL for Telegram webhooks in production | `""` |
| `PORT` | Webhook HTTP port | `8080` |

---

## 🚀 Quickstart & Local Execution

### 1. Local Python Setup

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run knowledge base validation
python crop_guard/knowledge/validate.py

# Run all unit and evaluation tests
pytest tests/ -v

# Start the Telegram bot in development (polling mode)
python main.py
```

### 2. Run with Docker Compose (Bot + PostgreSQL)

```bash
docker-compose up --build -d
```

---

## 🌿 How an Agronomist Verifies & Flips Catalog Entries

1. Open [`crop_guard/knowledge/treatments.json`](crop_guard/knowledge/treatments.json).
2. Locate entries flagged with `"verified": false` or `"TO_BE_VERIFIED"` in the dose fields.
3. Validate with state agricultural university (SAU), ICAR, or CIB&RC registered package of practices:
   - Verify `per_litre_water` and `per_acre` quantities.
   - Confirm safety recommendations, personal protective equipment (PPE), and `pre_harvest_interval_days`.
   - Update `source` citation with the specific university/ICAR bulletin.
4. Replace all `"TO_BE_VERIFIED"` strings with the verified dosage numbers.
5. Set `"verified": true`.
6. Run the catalog validation script:
   ```bash
   python crop_guard/knowledge/validate.py
   ```
   *Note: If an entry has `"verified": true` but still contains any `TO_BE_VERIFIED` field, `validate.py` will fail with an error to prevent unsafe deployment.*

---

## 📋 Human Review Checklist Before Production Launch

- [ ] **Agronomist Catalog Sign-Off**: Review every entry in `treatments.json`, confirm all dosages with local state packages of practices, replace `TO_BE_VERIFIED`, and flip `verified: true`.
- [ ] **BotFather Setup**: Create bot token via `@BotFather`, set profile description, avatar, and configure bot commands (`/start`, `/language`, `/help`, `/history`, `/cancel`, `/deletemydata`).
- [ ] **Webhook & SSL**: In production (`ENV=production`), configure HTTPS domain and set `WEBHOOK_URL`.
- [ ] **Real Farmer Field Image Benchmark**: Populate `tests/eval/` with 50+ real farmer smartphone photos captured across varied light, focus, and field conditions to tune the evaluation baseline.
- [ ] **Configure Admin IDs**: Add senior agronomist and tech lead Telegram IDs to `ADMIN_IDS` to access `/stats`.
