# Vandhan Connect
**From Rural Producers to Every Home**

An AI-ready rural marketplace MVP for Andhra Pradesh, designed for farmers, tribal producers, forest-area collectors, artisans and rural businesses.

## Technology
- Frontend: React + Vite, Tailwind CSS, Zustand
- Backend: Python Flask REST API
- Database: MongoDB (local Docker MongoDB for development; MongoDB Atlas for cloud)
- Authentication: JWT + bcrypt password hashing
- Product images: Cloudinary integration planned; image URL field supported in MVP
- Maps: Leaflet/OpenStreetMap planned
- AI: scikit-learn/local models planned
- Deployment: Docker + Render (later phase)

## Start locally (Docker)
1. Install Docker Desktop.
2. Copy `.env.example` to `.env`.
3. In the project root run:
   ```powershell
   docker compose up --build
   ```
4. Frontend: http://localhost:5173
5. Backend health: http://localhost:5000/api/health

## Start without Docker
Backend:
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item ..\.env.example ..\.env
python run.py
```
Frontend (new terminal):
```powershell
cd frontend
npm install
npm run dev
```

## Important
- This is the initial project foundation, not a production-ready commerce system.
- Do not add real customer data or accept real payments yet.
- Online payments, order fulfilment, delivery workflows, seller verification, compliance checks and AI are planned modules.
- Never commit `.env` or real credentials to GitHub.
- Forest produce listings must comply with applicable collection, transit, wildlife and state regulations. Food products may require FSSAI registration/licensing.

## Five development modules
1. Foundation & User Management
2. Rural Marketplace & Product Management
3. Shopping, Orders & Payments
4. Delivery, Logistics & Administration
5. AI, Analytics & Deployment

See `docs/PROJECT_DOCUMENTATION.md` for the full project plan.
