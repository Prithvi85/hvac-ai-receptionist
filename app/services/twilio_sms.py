import uuid
from twilio.rest import Client

from app.config import settings
from app.models import JobberBooking, SmsMessageLog


class TwilioSmsService:
    """
    Handles missed-call text-back, appointment confirmations, and reminders.
    Runs in mock mode automatically when MOCK_MODE=true or credentials are absent.
    """

    def __init__(self) -> None:
        self._logs: list[SmsMessageLog] = []
        self._client = None
        if not settings.mock_mode and settings.twilio_account_sid and settings.twilio_auth_token:
            self._client = Client(settings.twilio_account_sid, settings.twilio_auth_token)

    def _send(self, to_number: str, message_type: str, body: str) -> SmsMessageLog:
        if self._client:
            msg = self._client.messages.create(
                body=body,
                from_=settings.twilio_phone_number,
                to=to_number,
            )
            log = SmsMessageLog(
                id=msg.sid,
                to_number=to_number,
                from_number=settings.twilio_phone_number,
                message_type=message_type,
                body=body,
                status=msg.status or "queued",
                provider="twilio_live",
            )
        else:
            log = SmsMessageLog(
                id=f"SM_{uuid.uuid4().hex[:10]}",
                to_number=to_number,
                from_number=settings.twilio_phone_number,
                message_type=message_type,
                body=body,
                status="delivered_mock",
                provider="twilio_mock",
            )
        self._logs.insert(0, log)
        return log

    def send_missed_call_text_back(self, to_number: str) -> SmsMessageLog:
        body = (
            f"Hi! This is {settings.business_name}. Sorry we missed your call. "
            "Reply with what's going on (e.g., no cooling, furnace issue, or tune-up) "
            "and your address—our team will get you scheduled ASAP. "
            "If you smell gas or have a CO alarm, please call 911 immediately."
        )
        return self._send(to_number, "missed_call_text_back", body)

    def send_appointment_confirmation(self, booking: JobberBooking) -> SmsMessageLog:
        body = (
            f"{settings.business_name}: Confirmed! Job {booking.job_number} "
            f"({booking.service_type}) is scheduled for {booking.scheduled_start} "
            f"at {booking.address}. Reply R to reschedule or call us anytime."
        )
        return self._send(booking.phone, "appointment_confirmation", body)

    def send_appointment_reminder(self, booking: JobberBooking) -> SmsMessageLog:
        body = (
            f"Reminder from {settings.business_name}: Your technician is scheduled "
            f"for Job {booking.job_number} on {booking.scheduled_start} at {booking.address}. "
            "Reply YES to confirm or call us if you need to change your window."
        )
        return self._send(booking.phone, "appointment_reminder", body)

    def send_on_call_alert(self, caller_name: str, caller_phone: str, reason: str) -> SmsMessageLog:
        body = (
            f"[URGENT DISPATCH] {caller_name} ({caller_phone}) escalated by AI receptionist. "
            f"Reason: {reason}"
        )
        return self._send(settings.on_call_phone_number, "on_call_dispatch_alert", body)

    def list_logs(self) -> list[SmsMessageLog]:
        return list(self._logs)


sms_service = TwilioSmsService()
