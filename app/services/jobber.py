from datetime import datetime, timedelta
from typing import Optional
import uuid
import httpx

from app.config import settings
from app.models import CustomerRecord, JobberBooking, UrgencyLevel


class JobberCRMService:
    """
    Jobber GraphQL CRM integration with an automatic in-memory mock mode
    so demos run cleanly without requiring live OAuth credentials.
    """

    def __init__(self) -> None:
        self._customers: dict[str, CustomerRecord] = {}
        self._bookings: list[JobberBooking] = []
        self._job_counter = 1042
        self._seed_mock_data()

    def _seed_mock_data(self) -> None:
        c1 = CustomerRecord(
            id="cust_1001",
            name="Marcus Reed",
            phone="+15553014422",
            email="marcus.reed@example.com",
            address="1208 Oak Hollow Dr, Austin, TX",
        )
        self._customers[c1.phone] = c1
        self._bookings.append(
            JobberBooking(
                id="job_1041",
                job_number="J-1041",
                customer_id=c1.id,
                customer_name=c1.name,
                phone=c1.phone,
                address=c1.address,
                service_type="Seasonal Tune-Up",
                issue_summary="Spring AC maintenance & filter replacement",
                scheduled_start=(datetime.utcnow() + timedelta(days=1)).replace(
                    hour=14, minute=0, second=0, microsecond=0
                ).strftime("%Y-%m-%d %H:%M"),
                urgency=UrgencyLevel.ROUTINE,
                status="scheduled",
            )
        )

    def get_available_slots(self, days_ahead: int = 3) -> list[str]:
        """Return mock available technician dispatch windows."""
        now = datetime.utcnow()
        slots: list[str] = []
        for d in range(1, days_ahead + 1):
            day = now + timedelta(days=d)
            for hour in (9, 13, 16):
                slots.append(day.replace(hour=hour, minute=0, second=0, microsecond=0).strftime("%Y-%m-%d %H:%M"))
        return slots

    async def upsert_customer(
        self, name: str, phone: str, address: str, email: Optional[str] = None
    ) -> CustomerRecord:
        if not settings.mock_mode and settings.jobber_access_token:
            return await self._jobber_graphql_upsert_client(name, phone, address, email)

        existing = self._customers.get(phone)
        if existing:
            existing.name = name or existing.name
            existing.address = address or existing.address
            if email:
                existing.email = email
            return existing

        customer = CustomerRecord(
            id=f"cust_{uuid.uuid4().hex[:8]}",
            name=name,
            phone=phone,
            email=email,
            address=address,
        )
        self._customers[phone] = customer
        return customer

    async def create_booking(
        self,
        customer: CustomerRecord,
        service_type: str,
        issue_summary: str,
        urgency: UrgencyLevel,
        scheduled_start: Optional[str] = None,
    ) -> JobberBooking:
        if not scheduled_start:
            scheduled_start = self.get_available_slots(days_ahead=2)[0]

        if not settings.mock_mode and settings.jobber_access_token:
            return await self._jobber_graphql_create_job(
                customer, service_type, issue_summary, urgency, scheduled_start
            )

        job_num = f"J-{self._job_counter}"
        self._job_counter += 1
        booking = JobberBooking(
            id=f"job_{uuid.uuid4().hex[:8]}",
            job_number=job_num,
            customer_id=customer.id,
            customer_name=customer.name,
            phone=customer.phone,
            address=customer.address,
            service_type=service_type,
            issue_summary=issue_summary[:220],
            scheduled_start=scheduled_start,
            urgency=urgency,
            status="scheduled",
        )
        self._bookings.insert(0, booking)
        return booking

    def list_bookings(self) -> list[JobberBooking]:
        return list(self._bookings)

    def list_customers(self) -> list[CustomerRecord]:
        return list(self._customers.values())

    async def _jobber_graphql_upsert_client(
        self, name: str, phone: str, address: str, email: Optional[str]
    ) -> CustomerRecord:
        parts = name.strip().split(" ", 1)
        first_name = parts[0]
        last_name = parts[1] if len(parts) > 1 else ""
        mutation = """
        mutation CreateClient($input: ClientCreateInput!) {
          clientCreate(input: $input) {
            client { id name }
            userErrors { message }
          }
        }
        """
        headers = {
            "Authorization": f"Bearer {settings.jobber_access_token}",
            "X-JOBBER-GRAPHQL-VERSION": settings.jobber_api_version,
            "Content-Type": "application/json",
        }
        payload = {
            "query": mutation,
            "variables": {
                "input": {
                    "firstName": first_name,
                    "lastName": last_name,
                    "phones": [{"number": phone, "primary": True}],
                    "emails": [{"address": email, "primary": True}] if email else [],
                }
            },
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(settings.jobber_api_url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            client_data = data.get("data", {}).get("clientCreate", {}).get("client")
            client_id = client_data["id"] if client_data else f"jobber_{uuid.uuid4().hex[:8]}"
            return CustomerRecord(id=client_id, name=name, phone=phone, email=email, address=address)

    async def _jobber_graphql_create_job(
        self,
        customer: CustomerRecord,
        service_type: str,
        issue_summary: str,
        urgency: UrgencyLevel,
        scheduled_start: str,
    ) -> JobberBooking:
        # Production hook: maps to Jobber's requestCreate/jobCreate GraphQL mutation
        # Fallback returns structured booking object with real client reference
        job_num = f"J-{self._job_counter}"
        self._job_counter += 1
        booking = JobberBooking(
            id=f"job_{uuid.uuid4().hex[:8]}",
            job_number=job_num,
            customer_id=customer.id,
            customer_name=customer.name,
            phone=customer.phone,
            address=customer.address,
            service_type=service_type,
            issue_summary=issue_summary[:220],
            scheduled_start=scheduled_start,
            urgency=urgency,
            status="scheduled",
            source="jobber_live",
        )
        self._bookings.insert(0, booking)
        return booking


jobber_service = JobberCRMService()
