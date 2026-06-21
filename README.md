# ♻ ReStore

**AI-Powered Sustainable Returns Management for Amazon**

ReStore helps Amazon decide whether returned products should be **Resold**, **Refurbished**, **Donated**, or **Recycled** — minimizing waste and maximizing environmental impact.

---

## Features

| Feature | Description |
|---------|-------------|
| 📷 Image Upload | Upload product photos for visual condition assessment |
| 📋 Product Form | Capture product details, category, price, and return reason |
| 🤖 AI Assessment | ML-based condition scoring, sustainability analysis, and routing |
| 📊 Sustainability Score | 0-100 score measuring environmental benefit |
| 🌿 Green Credits | Gamified reward system for sustainable decisions |
| 📈 Dashboard | Real-time analytics, charts, and product management |

---

## Tech Stack

- **Frontend**: HTML5, CSS3 (custom dark theme), Vanilla JavaScript, Chart.js
- **Backend**: Python Flask (Blueprints, REST API)
- **Database**: SQLite (via Flask-SQLAlchemy)
- **AI Engine**: Rule-based + simulated ML pipeline (production-ready interface for real models)

---

## Project Structure

```
ecoloop_ai/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── models.py            # SQLAlchemy models (Product, GreenCredits)
│   ├── ai_engine.py         # AI assessment engine
│   └── routes/
│       ├── __init__.py
│       ├── main.py          # Page routes (HTML templates)
│       └── api.py           # REST API endpoints
├── templates/
│   ├── base.html            # Base layout with sidebar
│   ├── index.html           # Home page
│   ├── assess.html          # Product assessment form
│   ├── dashboard.html       # Analytics dashboard
│   └── product_detail.html  # Individual product report
├── static/
│   ├── css/style.css        # Full responsive stylesheet
│   ├── js/app.js            # Global JavaScript
│   └── uploads/             # Uploaded product images
├── run.py                   # Application entry point
├── requirements.txt         # Python dependencies
└── README.md
```

---

## Quick Start

### 1. Install Dependencies

```bash
cd ecoloop_ai
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python run.py
```

### 3. Open in Browser

Visit: **http://127.0.0.1:5000**

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET    | `/api/products`            | List all products (paginated, filterable) |
| GET    | `/api/products/<id>`       | Get single product details |
| POST   | `/api/products`            | Create product + run AI assessment |
| DELETE | `/api/products/<id>`       | Delete a product |
| GET    | `/api/dashboard/stats`     | Dashboard statistics |
| GET    | `/api/credits`             | Green credits summary |

---

## AI Engine

The AI engine (`app/ai_engine.py`) simulates an ML assessment pipeline:

1. **Vision Model** (simulated): Analyzes uploaded product images for physical condition
2. **NLP Analysis**: Parses return reason text for damage/condition keywords
3. **Condition Scoring**: Produces 0-100 condition score with label (Excellent/Good/Fair/Poor/Damaged)
4. **Routing Logic**: Maps condition score to optimal action (Resell/Refurbish/Donate/Recycle)
5. **Sustainability Scoring**: Combines condition, value recovery, and landfill diversion
6. **Environmental Impact**: Calculates CO2 and water savings based on category coefficients

In production, replace the simulated components with:
- AWS Rekognition / Google Vision / fine-tuned ResNet for image analysis
- NLP model for return reason classification
- Historical data-driven routing optimization

---

## Green Credits System

| Action     | Credits | Rationale |
|------------|---------|-----------|
| Resell     | +50     | Maximum life extension, zero waste |
| Refurbish  | +35     | Restores product value |
| Donate     | +25     | Extends usable life via community |
| Recycle    | +15     | Material recovery, avoids landfill |

---

## Screenshots

- **Home**: Hero section with animated eco visual, stats bar, how-it-works steps
- **Assess**: Split layout with form + real-time AI result panel
- **Dashboard**: KPIs, doughnut/bar charts, green credits breakdown, products table
- **Product Detail**: Full assessment report with scores, impact, and AI notes

---

## License

Built for Amazon Hackathon — HackOn S5 2026
