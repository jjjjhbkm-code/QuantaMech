# ⚙ QuantaMech — AI-Powered Mechanical Engineering Platform

<div align="center">

![QuantaMech Banner](https://img.shields.io/badge/QuantaMech-AI%20Engineering%20Platform-00e5ff?style=for-the-badge&logo=gear)
![Python](https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python)
![React](https://img.shields.io/badge/React-18-61dafb?style=for-the-badge&logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=for-the-badge&logo=fastapi)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Beta%20Launch-ff6b35?style=for-the-badge)

**The only AI platform that combines CAD Analysis + FEA + FMEA + Cost + Fatigue + Vibration + Weld in ONE system**

[🚀 Live Demo](#) · [📖 API Docs](#) · [📧 Contact](mailto:neel@quantamech.ai)

</div>

---

## 🎯 What is QuantaMech?

QuantaMech is an **AI-powered mechanical engineering platform** that replaces expensive simulation software like ANSYS (₹50 lakhs/year) and SolidWorks with intelligent automation — completely **FREE during beta launch**.

Upload a CAD file → Get instant stress analysis, failure prediction, cost estimation, fatigue life, vibration analysis, weld analysis and a professional PDF report — all powered by AI.

---

## ✨ Features

### 🤖 14 AI Modules

| Module | Description | Technology |
|--------|-------------|------------|
| **CAD Feature Recognition** | Extract geometry, mass, features from STL/OBJ | Trimesh + ML |
| **FEA Surrogate Model** | Predict stress, deformation, safety factor | XGBoost |
| **PINN Physics Solver** | Solve heat conduction & fluid flow | DeepXDE + PyTorch |
| **Generative Design** | Topology optimization + design variants | SIMP + VAE |
| **FMEA Engine** | Predict failure modes & RPN scores | XGBoost |
| **Cost Estimation AI** | Instant manufacturing cost from CAD | XGBoost |
| **Fatigue Life Prediction** | Cycles to failure, S-N curve analysis | Modified Goodman + ML |
| **Manufacturing Time** | Machining time + delivery date | XGBoost |
| **Vibration Analysis** | Natural frequencies, resonance risk | Modal Analysis + ML |
| **Weld Joint Analysis** | Weld strength, failure modes, NDT | AWS D1.1 + ML |
| **PDF Report Generator** | Professional client-ready reports | ReportLab |
| **Auth System** | JWT login/register | FastAPI Security |
| **Rate Limiting** | API abuse prevention | SlowAPI |
| **Database Storage** | Save all analyses | PostgreSQL |

---

## 🚀 Quick Start

### Prerequisites
```bash
Python 3.11+
Node.js 18+
Docker Desktop
```

### Backend Setup
```bash
# Clone repository
git clone https://github.com/jjjjhbkm-code/QuantaMech.git
cd QuantaMech/backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Start server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup
```bash
cd frontend/quantamech-ui

# Install dependencies
npm install

# Start development server
npm run dev
```

### Database Setup
```bash
# Start PostgreSQL with Docker
docker run --name quantamech-db \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=quantamech \
  -p 5432:5432 \
  -d postgres:15
```

---

## 🏗️ Architecture
```
┌─────────────────────────────────────────────────────┐
│                 React Frontend                       │
│         (Vite + TailwindCSS + Framer Motion)        │
└─────────────────────┬───────────────────────────────┘
                      │ HTTP/REST API
┌─────────────────────▼───────────────────────────────┐
│                 FastAPI Backend                      │
│                                                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │
│  │CAD Parser│  │Surrogate │  │  PINN Solver      │  │
│  │(Trimesh) │  │(XGBoost) │  │  (DeepXDE+PyTorch)│  │
│  └──────────┘  └──────────┘  └──────────────────┘  │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │
│  │Generative│  │   FMEA   │  │  Cost Estimator   │  │
│  │(SIMP+VAE)│  │(XGBoost) │  │  (XGBoost)        │  │
│  └──────────┘  └──────────┘  └──────────────────┘  │
└─────────────────────┬───────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────┐
│              PostgreSQL Database                     │
│          (Analysis history & reports)               │
└─────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure
```
QuantaMech/
├── backend/
│   ├── app/
│   │   ├── api/routes/        # API endpoints
│   │   ├── services/          # AI/ML modules
│   │   │   ├── cad_parser/    # CAD feature extraction
│   │   │   ├── surrogate/     # FEA surrogate model
│   │   │   ├── pinn/          # Physics-Informed NN
│   │   │   ├── generative/    # Topology optimization
│   │   │   ├── fmea/          # Failure analysis
│   │   │   ├── cost_estimator/# Cost prediction
│   │   │   ├── fatigue/       # Fatigue life
│   │   │   ├── time_estimator/# Manufacturing time
│   │   │   ├── vibration/     # Modal analysis
│   │   │   └── weld/          # Weld analysis
│   │   ├── core/              # Config, DB, security
│   │   └── models/            # Database models
│   └── requirements.txt
├── frontend/
│   └── quantamech-ui/
│       ├── src/
│       │   ├── pages/         # React pages
│       │   ├── components/    # Reusable components
│       │   ├── services/      # API calls
│       │   └── context/       # Theme context
│       └── package.json
├── data/
│   ├── processed/             # Training datasets
│   ├── models/                # Trained ML models
│   └── reports/               # Generated PDFs
└── docker/
    └── docker-compose.yml
```

---

## 🔧 Tech Stack

### Backend
| Technology | Purpose |
|-----------|---------|
| **FastAPI** | REST API framework |
| **PyTorch** | Deep learning (PINN) |
| **XGBoost** | ML predictions |
| **DeepXDE** | Physics-Informed Neural Networks |
| **Trimesh** | 3D CAD file processing |
| **SQLAlchemy** | Database ORM |
| **PostgreSQL** | Data storage |
| **ReportLab** | PDF generation |
| **SlowAPI** | Rate limiting |

### Frontend
| Technology | Purpose |
|-----------|---------|
| **React 18** | UI framework |
| **Vite** | Build tool |
| **Framer Motion** | Animations |
| **React Router** | Navigation |
| **Axios** | API calls |
| **React Hot Toast** | Notifications |

---

## 📊 API Documentation

Once running, visit: `http://localhost:8000/docs`

### Key Endpoints
```
POST /api/v1/pipeline/analyze     → Full analysis pipeline
GET  /api/v1/pipeline/history     → Analysis history
POST /api/v1/cost/estimate        → Cost estimation
POST /api/v1/fatigue/predict      → Fatigue life
POST /api/v1/vibration/analyze    → Vibration analysis
POST /api/v1/weld/analyze         → Weld analysis
POST /api/v1/time/estimate        → Manufacturing time
POST /api/v1/auth/register        → User registration
POST /api/v1/auth/login           → User login
```

---

## 🌍 Deployment

### Railway (Recommended)
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Deploy
railway up
```

### Docker
```bash
docker-compose up --build
```

---

## 📈 Roadmap

- [x] CAD Feature Recognition
- [x] FEA Surrogate Model
- [x] PINN Physics Solver
- [x] Generative Design
- [x] FMEA Engine
- [x] Cost Estimation AI
- [x] Fatigue Life Prediction
- [x] Manufacturing Time Estimator
- [x] Vibration & Modal Analysis
- [x] Weld Joint Analysis
- [ ] Bearing Life Predictor
- [ ] Gear Design AI
- [ ] Pressure Vessel Analysis
- [ ] Material Selection AI
- [ ] Mobile App

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 👨‍💻 Author

**Neel Mondal**
- 🎓 Department of Physics, Jadavpur University
- 📧 neel1976mondal@gmail.com
  
- 🐙 [GitHub](https://github.com/jjjjhbkm-code)

---

## 📄 License

This project is licensed under the MIT License.

---

## ⭐ Support

If you find QuantaMech helpful, please give it a ⭐ on GitHub!

It helps more engineers discover this tool and makes the project grow.

---

<div align="center">

**Built with ❤️ in India 🇮🇳**

*Democratizing engineering simulation for every engineer in the world*

⚙ QuantaMech v2.0 — AI-Powered Mechanical Engineering Platform

</div>
