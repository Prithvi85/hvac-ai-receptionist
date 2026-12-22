import re
from app.config import settings
from app.models import RouteDecision, TriageResult, UrgencyLevel

# Life-safety / immediate dispatch rules
EMERGENCY_RULES: list[tuple[str, str, str]] = [
    (
        "gas_leak",
        r"\b(gas\s*leak|smell\s*(of\s*)?gas|rotten\s*egg|mercaptan)\b",
        "Potential gas leak detected. Advise caller to evacuate and call 911/gas utility, then escalate to on-call lead.",
    ),
    (
        "carbon_monoxide",
        r"\b(carbon\s*monoxide|co\s*alarm|co\s*detector|beeping\s*co)\b",
        "Carbon monoxide alarm triggered. Advise immediate evacuation and escalate to on-call team.",
    ),
    (
        "electrical_fire_risk",
        r"\b(burning\s*smell|smoke|sparks?|arcing|fire|electrical\s*smell)\b",
        "Possible electrical hazard or burning smell from HVAC unit. Advise shutting off breaker if safe and escalate immediately.",
    ),
]

# High-priority urgent service rules -> on-call transfer
URGENT_RULES: list[tuple[str, str, str]] = [
    (
        "no_heat_emergency",
        r"\b(no\s*heat|furnace\s*(is\s*)?(dead|out|not\s*working)|freezing|below\s*freezing)\b",
        "Loss of heat reported. Route to on-call technician.",
    ),
    (
        "no_cooling_urgent",
        r"\b(no\s*ac|no\s*cooling|ac\s*(is\s*)?(dead|out|not\s*blowing\s*cold)|over\s*90|elderly|infant|medical)\b",
        "Critical cooling outage or vulnerable household member mentioned. Route to on-call technician.",
    ),
    (
        "active_water_leak",
        r"\b(water\s*leak(ing)?|flooding|dripping\s*from\s*ceiling|overflowing\s*drain\s*pan|standing\s*water)\b",
        "Active condensate or water leak risking property damage. Route to on-call technician.",
    ),
    (
        "refrigerant_leak",
        r"\b(refrigerant|freon|chemical\s*smell|hissing\s*pipe|frozen\s*coil)\b",
        "Possible refrigerant leak or severely iced coil. Route to on-call technician.",
    ),
]


def evaluate_call_escalation(transcript: str) -> TriageResult:
    """Apply agreed HVAC escalation rules to classify an inbound call."""
    text = (transcript or "").lower()

    matched_emergency: list[str] = []
    reasons: list[str] = []
    for rule_name, pattern, reason in EMERGENCY_RULES:
        if re.search(pattern, text):
            matched_emergency.append(rule_name)
            reasons.append(reason)

    if matched_emergency:
        return TriageResult(
            urgency=UrgencyLevel.EMERGENCY,
            route=RouteDecision.TRANSFER_ON_CALL,
            matched_rules=matched_emergency,
            reason=reasons[0],
            safety_message=(
                "For your safety, please leave the home immediately if you smell gas, "
                "hear a CO alarm, or see smoke, and call 911 from outside. "
                "I am transferring you to our on-call emergency dispatcher now."
            ),
            transfer_number=settings.on_call_phone_number,
        )

    matched_urgent: list[str] = []
    for rule_name, pattern, reason in URGENT_RULES:
        if re.search(pattern, text):
            matched_urgent.append(rule_name)
            reasons.append(reason)

    if matched_urgent:
        return TriageResult(
            urgency=UrgencyLevel.URGENT,
            route=RouteDecision.TRANSFER_ON_CALL,
            matched_rules=matched_urgent,
            reason=reasons[0],
            transfer_number=settings.on_call_phone_number,
        )

    return TriageResult(
        urgency=UrgencyLevel.ROUTINE,
        route=RouteDecision.BOOK_APPOINTMENT,
        matched_rules=["routine_service"],
        reason="No emergency or urgent safety rules matched. Proceed to live Jobber booking.",
    )
