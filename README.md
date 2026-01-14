# DCB-5322-EventAI

A full-stack web application with frontend, backend, and database layers.

## Project Structure

```
DCB-5322-EventAI/
├── frontend/          # React frontend application
├── backend/           # Node.js/Express + Python/FastAPI backend
│   ├── app/           # Python FastAPI application
│   ├── config/        # Configuration files
├── database/          # Database migrations, seeds, and schemas
└── README.md
```

## Tech Stack

### Frontend
- React
- CSS/Styling framework 

### Backend
- Node.js
- Express.js
- FastAPI
- RESTful API architecture

## Prerequisites
- Docker Desktop (or Docker Engine + Docker Compose)
- Firebase service account JSON file (place it at `backend/config/firebase-service-account.json`)
- OpenAI API key

## Quick Start with Docker Compose (Recommended)

1. **Clone the repository**
```bash
git clone https://github.com/jacksonians/DCB-5322-EventAI.git
cd DCB-5322-EventAI
```

2. **Set up environment variables**
   
   Create a `.env` file in the `backend/` directory:
   ```bash
   # OpenAI API Key (required)
   OPENAI_API_KEY=your_openai_api_key
   
   # Or set it as an environment variable before running docker compose:
   export OPENAI_API_KEY=your_openai_api_key
   
   # JWT Secret (optional, defaults provided)
   JWT_SECRET=your-secret-key-change-this-in-production
   
   # Email Service (for password reset, optional)
   EMAIL_SERVICE=gmail
   EMAIL_USER=your-email@gmail.com
   EMAIL_PASSWORD=your-app-password
   ```
This will start all three services:
- **Frontend** (React/Vite) at `http://localhost:3000`
- **Auth Service** (Node.js/Express) at `http://localhost:5001`
- **Python API** (FastAPI) at `http://localhost:8000`
- **API Documentation** at `http://localhost:8000/docs`


## Manual Installation

If you prefer to run without Docker:

1. **Install dependencies**
```bash
npm run install:all
```

2. **Set up environment variables**
```bash
cp backend/.env.example backend/.env
# Edit backend/.env with your configuration
```

3. **Start development servers**
```bash
npm run dev
```
