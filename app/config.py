from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    mock_mode: bool = True

    # Vapi
    vapi_api_key: str = ""
    vapi_webhook_secret: str = ""
    on_call_phone_number: str = "+15550199999"

    # Twilio
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_phone_number: str = "+15550100001"

    # Jobber
    jobber_api_url: str = "https://api.getjobber.com/api/graphql"
    jobber_access_token: str = ""
    jobber_api_version: str = "2025-01-20"

    # Business
    business_name: str = "Apex Comfort HVAC"
    business_timezone: str = "America/Chicago"


settings = Settings()
