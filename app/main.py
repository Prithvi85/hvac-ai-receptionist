from pathlib import Path
from typing import Any
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.escalation import evaluate_call_escalation
from app.models import (
    CallLog,
    MissedCallRequest,
    RouteDecision,
    SimulatedCallRequest,
)
from app.services.jobber import jobber_service
from app.services.twilio_sms import sms_service
from app.vapi_config import build_vapi_assistant_config

app = FastAPI(
    title=f"{settings.business_name} - AI Receptionist & Dispatch API",
    version="1.0.0",
    description="Voice AI receptionist (Vapi), escalation routing, Jobber CRM sync, and Twilio SMS automation.",
)

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

_call_logs: list[CallLog] = []


async def _process_call(payload: SimulatedCallRequest) -> dict[str, Any]:
    triage = evaluate_call_escalation(payload.transcript)
    sms_ids: list[str] = []
    booking_data = None

    customer = await jobber_service.upsert_customer(
        name=payload.caller_name,
        phone=payload.caller_phone,
        address=payload.address,
        email=payload.email,
    )

    if triage.route == RouteDecision.TRANSFER_ON_CALL:
        alert = sms_service.send_on_call_alert(
            caller_name=payload.caller_name,
            caller_phone=payload.caller_phone,
            reason=triage.reason,
        )
        sms_ids.append(alert.id)
    else:
        booking = await jobber_service.create_booking(
            customer=customer,
            service_type=payload.service_type,
            issue_summary=payload.transcript,
            urgency=triage.urgency,
            scheduled_start=payload.preferred_slot,
        )
        booking_data = booking.model_dump(mode="json")
        confirm_sms = sms_service.send_appointment_confirmation(booking)
        sms_ids.append(confirm_sms.id)

    call_log = CallLog(
        id=f"call_{uuid.uuid4().hex[:8]}",
        caller_name=payload.caller_name,
        caller_phone=payload.caller_phone,
        address=payload.address,
        transcript=payload.transcript,
        triage=triage,
        booking_id=booking_data["id"] if booking_data else None,
        sms_sent=sms_ids,
    )
    _call_logs.insert(0, call_log)

    return {
        "call_id": call_log.id,
        "triage": triage.model_dump(mode="json"),
        "customer": customer.model_dump(mode="json"),
        "booking": booking_data,
        "sms_sent_ids": sms_ids,
    }


@app.get("/")
async def serve_dashboard():
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "mock_mode": settings.mock_mode,
        "business_name": settings.business_name,
    }


@app.get("/api/state")
async def get_dashboard_state():
    return {
        "mock_mode": settings.mock_mode,
        "business_name": settings.business_name,
        "on_call_number": settings.on_call_phone_number,
        "available_slots": jobber_service.get_available_slots(days_ahead=3),
        "bookings": [b.model_dump(mode="json") for b in jobber_service.list_bookings()],
        "sms_logs": [s.model_dump(mode="json") for s in sms_service.list_logs()],
        "call_logs": [c.model_dump(mode="json") for c in _call_logs],
    }


@app.get("/api/vapi-config")
async def get_vapi_config(request: Request):
    base_url = str(request.base_url).rstrip("/")
    return build_vapi_assistant_config(server_base_url=base_url)


@app.post("/api/simulate/call")
async def simulate_call(payload: SimulatedCallRequest):
    return await _process_call(payload)


@app.post("/api/simulate/missed-call")
async def simulate_missed_call(payload: MissedCallRequest):
    log = sms_service.send_missed_call_text_back(payload.From)
    return {"status": "text_back_sent", "sms": log.model_dump(mode="json")}


@app.post("/api/bookings/{booking_id}/remind")
async def send_booking_reminder(booking_id: str):
    for b in jobber_service.list_bookings():
        if b.id == booking_id:
            log = sms_service.send_appointment_reminder(b)
            return {"status": "reminder_sent", "sms": log.model_dump(mode="json")}
    return JSONResponse(status_code=404, content={"error": "Booking not found"})


@app.post("/webhooks/vapi")
async def vapi_webhook(request: Request):
    """
    Production webhook endpoint for Vapi tool-calls and end-of-call reports.
    """
    body = await request.json()
    message = body.get("message", body)
    msg_type = message.get("type", "")

    if msg_type == "tool-calls":
        results = []
        for tool_call in message.get("toolCalls", []):
            fn = tool_call.get("function", {})
            args = fn.get("arguments", {})
            if fn.get("name") == "triage_and_dispatch":
                sim = SimulatedCallRequest(
                    caller_name=args.get("caller_name", "Unknown Caller"),
                    caller_phone=args.get("caller_phone", "+15550000000"),
                    address=args.get("address", ""),
                    transcript=args.get("issue_summary", ""),
                    service_type=args.get("service_type", "AC Repair"),
                    preferred_slot=args.get("preferred_slot"),
                )
                outcome = await _process_call(sim)
                results.append(
                    {
                        "toolCallId": tool_call.get("id"),
                        "result": outcome,
                    }
                )
        return {"results": results}

    return {"status": "received", "type": msg_type}


@app.post("/webhooks/twilio/missed-call")
async def twilio_missed_call_webhook(request: Request):
    """
    Production Twilio Voice Status Callback webhook.
    Triggers missed-call text-back on no-answer, busy, or failed calls.
    """
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        data = await request.json()
    else:
        form = await request.form()
        data = dict(form)

    call_status = str(data.get("CallStatus", "")).lower()
    from_number = str(data.get("From", ""))

    if call_status in {"no-answer", "busy", "failed"} and from_number:
        log = sms_service.send_missed_call_text_back(from_number)
        return {"status": "text_back_sent", "sms_id": log.id}

    return {"status": "ignored", "call_status": call_status}
