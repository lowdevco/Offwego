# Offwego — Kerala Mini Trip Planner

Offwego is a lightweight, stateless Django web application that generates dynamic, time-based trip itineraries across all 14 districts of Kerala using AI with real-world OpenStreetMap geocoding and interactive Leaflet maps.

---

---

## Local Setup

1. **Create and activate virtual environment**, then install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. **Configure environment variables**:
   Copy `.env.example` to `.env` and add your API keys:
   ```env
   SECRET_KEY=your-secret-key
   DEBUG=True
   ALLOWED_HOSTS=127.0.0.1,localhost
   AI_PROVIDER=groq
   GROQ_API_KEY=your-groq-api-key
   GEMINI_API_KEY=your-gemini-api-key
   ```
3. **Run migrations (for Django sessions) & start the server**:
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```
4. Open `http://127.0.0.1:8000/planner/` in your browser.
