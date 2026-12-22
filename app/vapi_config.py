from app.config import settings


def build_vapi_assistant_config(server_base_url: str = "https://your-domain.com") -> dict:
    """
    Ready-to-deploy Vapi Assistant configuration for an HVAC 24/7 AI Receptionist.
    Can be POSTed directly to https://api.vapi.ai/assistant.
    """
    return {
        "name": f"{settings.business_name} - 24/7 AI Receptionist",
        "firstMessage": (
            f"Thanks for calling {settings.business_name}! "
            "I'm the virtual receptionist. How can I help with your heating or cooling today?"
        ),
        "transcriber": {
            "provider": "deepgram",
            "model": "nova-2",
            "language": "en-US",
        },
        "voice": {
            "provider": "11labs",
            "voiceId": "rachel",
        },
        "model": {
            "provider": "openai",
            "model": "gpt-4o-mini",
            "temperature": 0.2,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        f"You are the 24/7 AI phone receptionist for {settings.business_name}. "
                        "Your job is to warmly greet callers, identify whether the issue is an emergency, "
                        "urgent, or routine, collect their full name, phone number, service address, and "
                        "issue summary, and then call the `triage_and_dispatch` tool. "
                        "EMERGENCY RULES: If the caller mentions a gas smell, carbon monoxide alarm, smoke, "
                        "or burning electrical smell, immediately advise them to evacuate and call 911, "
                        "then trigger `triage_and_dispatch` to transfer to the on-call team. "
                        "Keep responses concise, calm, and natural for phone audio."
                    ),
                }
            ],
            "tools": [
                {
                    "type": "function",
                    "function": {
                        "name": "triage_and_dispatch",
                        "description": (
                            "Evaluate HVAC escalation rules, sync customer to Jobber CRM, "
                            "either transfer urgent calls to on-call or book routine appointments, "
                            "and send SMS confirmation via Twilio."
                        ),
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "caller_name": {"type": "string"},
                                "caller_phone": {"type": "string"},
                                "address": {"type": "string"},
                                "service_type": {
                                    "type": "string",
                                    "enum": [
                                        "AC Repair",
                                        "Heating Repair",
                                        "Seasonal Tune-Up",
                                        "Thermostat Issue",
                                        "Water Leak / Drain Line",
                                        "Gas / CO Emergency",
                                    ],
                                },
                                "issue_summary": {"type": "string"},
                                "preferred_slot": {"type": "string"},
                            },
                            "required": ["caller_name", "caller_phone", "address", "issue_summary"],
                        },
                    },
                    "server": {"url": f"{server_base_url}/webhooks/vapi"},
                }
            ],
        },
        "serverUrl": f"{server_base_url}/webhooks/vapi",
    }
