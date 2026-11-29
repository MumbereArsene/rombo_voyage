import io
import secrets
import string

import qrcode
from django.core.files.base import ContentFile

from apps.tickets.models import Ticket


def _token(n=10):
    alphabet = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(n))


def issue_tickets_for_booking(booking):
    existing = list(Ticket.objects.filter(booking=booking))
    if existing:
        return existing
    tickets = []
    for bs in booking.booking_seats.select_related("seat", "booking"):
        number = f"TKT-{_token(10)}"
        # Token opaque: no personal data in QR (CDC v2)
        payload = f"ROMBO.{_token(24)}"
        ticket = Ticket.objects.create(
            agency=booking.agency,
            number=number,
            qr_payload=payload,
            booking=booking,
            booking_seat=bs,
            passenger_name=bs.passenger_name or booking.passenger_name,
            seat_number=bs.seat.number,
            trip=booking.trip,
            price=bs.price,
        )
        try:
            ticket.pdf_file.save(f"{number}.pdf", generate_ticket_pdf(ticket), save=True)
        except Exception:
            # PDF optional if WeasyPrint deps missing
            pass
        tickets.append(ticket)
    return tickets


def generate_qr_image(payload: str) -> bytes:
    img = qrcode.make(payload)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def generate_ticket_pdf(ticket) -> ContentFile:
    """Generate a simple PDF; falls back to QR PNG wrapped content if WeasyPrint unavailable."""
    try:
        from weasyprint import HTML

        html = f"""
        <html><body style="font-family: sans-serif; padding: 24px;">
          <h1 style="color:#1D4ED7;">Rombo Voyage</h1>
          <h2>{ticket.agency.name}</h2>
          <p><strong>Billet:</strong> {ticket.number}</p>
          <p><strong>Voyageur:</strong> {ticket.passenger_name}</p>
          <p><strong>Trajet:</strong> {ticket.trip.route}</p>
          <p><strong>Date:</strong> {ticket.trip.departure_date} {ticket.trip.departure_time}</p>
          <p><strong>Siège:</strong> {ticket.seat_number}</p>
          <p><strong>Prix:</strong> {ticket.price}</p>
          <p><strong>Réf:</strong> {ticket.booking.reference}</p>
          <p>QR: {ticket.qr_payload}</p>
        </body></html>
        """
        pdf_bytes = HTML(string=html).write_pdf()
        return ContentFile(pdf_bytes)
    except Exception:
        return ContentFile(generate_qr_image(ticket.qr_payload), name=f"{ticket.number}.png")


def verify_ticket_payload(payload: str):
    try:
        return Ticket.objects.select_related("trip", "agency", "booking").get(qr_payload=payload)
    except Ticket.DoesNotExist:
        try:
            return Ticket.objects.select_related("trip", "agency", "booking").get(number=payload)
        except Ticket.DoesNotExist:
            return None