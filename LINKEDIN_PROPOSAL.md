# Ready-to-Send LinkedIn Application — Intelliifyx

## 1. LinkedIn Comment
> AI HVAC

---

## 2. LinkedIn DM Proposal

Hi Intelliifyx team,

I saw your post for the **HVAC AI Receptionist & Dispatch System** and would love to help build this.

I already have a working MVP demo built on my recommended stack—**Vapi + Twilio + Jobber**—that handles:
- **24/7 inbound Voice AI** (Vapi with Deepgram Nova-2 + GPT-4o-mini tool-calling)
- **Deterministic escalation & safety routing** (gas leaks, CO alarms, burning smells, no-heat/no-cool outages, and water leaks route straight to the on-call team with a safety script + instant SMS alert)
- **Live Jobber CRM sync** (customer upsert, slot availability lookup, and job creation)
- **Twilio SMS automation** (missed-call text-back, booking confirmations, and appointment reminders)
- **Clean FastAPI backend + handover docs** (`.env.example`, Vapi assistant JSON export, webhook endpoints, and runbook)

### Why This Stack
- **Vapi**: Lowest-latency voice pipeline for real-time interruptions, warm transfers, and reliable tool-calling.
- **Twilio**: Industry-standard telephony, status callbacks for instant missed-call text-back, and A2P-compliant SMS.
- **Jobber**: Clean GraphQL API for customer records and scheduling (and the adapter layer makes swapping to ServiceTitan or Housecall Pro straightforward later).

### Proposed Milestone Plan ($4,200 total, within your $3,000–$5,000 budget)
1. **Milestone 1 ($1,200) — Architecture & Voice AI Core**: Vapi assistant setup, HVAC prompt tuning, escalation rules engine, and on-call warm transfer testing.
2. **Milestone 2 ($1,500) — Jobber CRM Integration**: OAuth setup, customer upsert, availability checking, and live job booking sync.
3. **Milestone 3 ($1,000) — Twilio SMS Automation**: Missed-call text-back webhook, appointment confirmations, and reminder flows.
4. **Milestone 4 ($500) — QA, Deployment & Handover**: End-to-end call testing, production deployment, runbook, and walkthrough.

### Demo
- *(Attach a 60–90 sec Loom video clicking through the local dashboard at `http://localhost:8000`, showing the Gas Leak preset, No Heat preset, AC Tune-Up booking, and Missed-Call Text-Back.)*
- *(Optional: link to your GitHub repo once pushed.)*

Happy to hop on a quick 15-minute call to walk through the demo and confirm your client's exact escalation rules and Jobber setup.

Best,  
[Your Name]
