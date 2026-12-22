# HVAC AI Receptionist & Dispatch System (Vapi + Twilio + Jobber)

A production-structured **24/7 Voice AI Receptionist & Dispatch MVP** built with **FastAPI**, **Vapi**, **Twilio SMS**, and **Jobber GraphQL CRM**.

Runs out-of-the-box in **mock mode** (`MOCK_MODE=true`) with no API keys required so you can demo the full call-triage, booking, and SMS workflow immediately.

## Features
- **24/7 Voice AI Receptionist (`app/vapi_config.py`)**: Ready-to-import Vapi assistant configuration (Deepgram Nova-2 STT, ElevenLabs voice, GPT-4o-mini tool-calling).
- **Escalation & Safety Routing (`app/escalation.py`)**:
  - **Emergency** (gas leak, CO alarm, smoke/burning smell): Safety evacuation script + immediate transfer to on-call + Twilio SMS dispatch alert.
  - **Urgent** (no heat in freezing weather, no AC outage, active water/refrigerant leak): Transfer to on-call + dispatch alert.
  - **Routine** (tune-up, filter change, thermostat issue): Live booking into Jobber CRM + confirmation SMS.
- **Jobber CRM Sync (`app/services/jobber.py`)**: Customer upsert + job creation with mock mode fallback and live GraphQL hook.
- **Twilio SMS Automation (`app/services/twilio_sms.py`)**: Missed-call text-back, appointment confirmations, appointment reminders, and on-call dispatch alerts.
- **Interactive Demo Dashboard (`static/index.html`)**: Test presets, simulate inbound calls & missed calls, view Jobber bookings, send reminders, and inspect Twilio SMS logs.

## Quick Start (Mock Mode)

```bash
cd /home/antigravity/hvac-ai-receptionist
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Open `http://localhost:8000` in your browser to use the interactive demo dashboard.

## Switching to Production
1. Copy `.env.example` to `.env`.
2. Set `MOCK_MODE=false`.
3. Fill in `VAPI_API_KEY`, `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER`, `ON_CALL_PHONE_NUMBER`, and `JOBBER_ACCESS_TOKEN`.
4. Fetch your ready-to-import Vapi assistant JSON from `GET /api/vapi-config`.
5. Point Twilio's Voice Status Callback URL to `https://your-domain.com/webhooks/twilio/missed-call`.
6. Point Vapi's Server URL to `https://your-domain.com/webhooks/vapi`.

## API Endpoints
| Method | Path | Purpose |
|---|---|---|
| `GET` | `/` | Interactive Demo Dashboard |
| `GET` | `/health` | Health & mode status |
| `GET` | `/api/state` | Current bookings, SMS logs, call logs |
| `GET` | `/api/vapi-config` | Ready-to-deploy Vapi assistant JSON |
| `POST` | `/api/simulate/call` | Simulate inbound call triage + CRM sync + SMS |
| `POST` | `/api/simulate/missed-call` | Simulate missed-call text-back |
| `POST` | `/api/bookings/{id}/remind` | Send appointment reminder SMS |
| `POST` | `/webhooks/vapi` | Production Vapi tool-call webhook |
| `POST` | `/webhooks/twilio/missed-call` | Production Twilio status callback |
