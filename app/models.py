from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class UrgencyLevel(str, Enum):
    EMERGENCY = "emergency"
    URGENT = "urgent"
    ROUTINE = "routine"


class RouteDecision(str, Enum):
    TRANSFER_ON_CALL = "transfer_on_call"
    BOOK_APPOINTMENT = "book_appointment"
    CALLBACK_REQUEST = "callback_request"


class TriageResult(BaseModel):
    urgency: UrgencyLevel
    route: RouteDecision
    matched_rules: list[str] = Field(default_factory=list)
    reason: str
    safety_message: Optional[str] = None
    transfer_number: Optional[str] = None


class CustomerRecord(BaseModel):
    id: str
    name: str
    phone: str
    email: Optional[str] = None
    address: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class JobberBooking(BaseModel):
    id: str
    job_number: str
    customer_id: str
    customer_name: str
    phone: str
    address: str
    service_type: str
    issue_summary: str
    scheduled_start: str
    urgency: UrgencyLevel
    status: str = "scheduled"
    source: str = "vapi_voice_ai"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class SmsMessageLog(BaseModel):
    id: str
    to_number: str
    from_number: str
    message_type: str  # missed_call_text_back | appointment_confirmation | appointment_reminder
    body: str
    status: str
    provider: str = "twilio_mock"
    created_at: datetime = Field(default_factory=datetime.utcnow)


class CallLog(BaseModel):
    id: str
    caller_name: str
    caller_phone: str
    address: str = ""
    transcript: str
    triage: TriageResult
    booking_id: Optional[str] = None
    sms_sent: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class SimulatedCallRequest(BaseModel):
    caller_name: str = "Sarah Jenkins"
    caller_phone: str = "+15552345678"
    address: str = "742 Evergreen Terrace, Austin, TX"
    transcript: str
    service_type: str = "AC Repair"
    preferred_slot: Optional[str] = None
    email: Optional[str] = None


class MissedCallRequest(BaseModel):
    From: str = "+15558765432"
    To: str = "+15550100001"
    CallStatus: str = "no-answer"
