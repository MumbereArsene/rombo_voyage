from django.contrib import messages
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import CreateView, ListView, TemplateView

from apps.agencies.models import Agency
from apps.bookings.models import Booking
from apps.core.mixins import AgencyRequiredMixin, SuperAdminRequiredMixin, TravelerRequiredMixin
from apps.reviews.models import Review, ReviewReport, ReviewResponse
from apps.reviews.services import agency_rating_stats, can_review_booking, eligible_bookings_for_review


class TravelerReviewsView(TravelerRequiredMixin, TemplateView):
    template_name = "traveler/reviews.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["eligible"] = eligible_bookings_for_review(self.request.user)
        ctx["my_reviews"] = Review.objects.filter(traveler=self.request.user).select_related(
            "agency", "trip"
        )
        return ctx

    def post(self, request, *args, **kwargs):
        booking = get_object_or_404(Booking, pk=request.POST.get("booking_id"), traveler=request.user)
        if not can_review_booking(request.user, booking):
            messages.error(request, "Cette réservation n'est pas éligible à un avis.")
            return redirect("traveler:reviews")
        Review.objects.create(
            agency=booking.agency,
            traveler=request.user,
            booking=booking,
            trip=booking.trip,
            rating=int(request.POST.get("rating", 5)),
            punctuality=request.POST.get("punctuality") or None,
            comfort=request.POST.get("comfort") or None,
            welcome=request.POST.get("welcome") or None,
            conditions=request.POST.get("conditions") or None,
            comment=request.POST.get("comment", "").strip(),
        )
        messages.success(request, "Merci pour votre avis.")
        return redirect("traveler:reviews")


class AgencyReviewsView(AgencyRequiredMixin, ListView):
    model = Review
    template_name = "agency/reviews.html"
    context_object_name = "reviews"
    paginate_by = 20

    def get_queryset(self):
        return Review.objects.filter(agency=self.request.agency).select_related("traveler", "trip")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["stats"] = agency_rating_stats(self.request.agency)
        return ctx

    def post(self, request, *args, **kwargs):
        review = get_object_or_404(Review, pk=request.POST.get("review_id"), agency=request.agency)
        action = request.POST.get("action")
        if action == "respond":
            ReviewResponse.objects.update_or_create(
                review=review,
                defaults={
                    "agency": request.agency,
                    "author": request.user,
                    "body": request.POST.get("body", "").strip(),
                },
            )
            messages.success(request, "Réponse publiée.")
        elif action == "report":
            ReviewReport.objects.create(
                review=review,
                reporter=request.user,
                reason=request.POST.get("reason", "Signalement agence"),
            )
            messages.info(request, "Avis signalé à la modération.")
        return redirect("agency:reviews")


class SuperAdminReviewsView(SuperAdminRequiredMixin, ListView):
    model = Review
    template_name = "superadmin/reviews.html"
    context_object_name = "reviews"
    paginate_by = 40

    def get_queryset(self):
        return Review.objects.select_related("agency", "traveler").all()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["reports"] = ReviewReport.objects.filter(status=ReviewReport.Status.OPEN).select_related(
            "review"
        )
        return ctx

    def post(self, request, *args, **kwargs):
        review = get_object_or_404(Review, pk=request.POST.get("review_id"))
        status = request.POST.get("status")
        if status in dict(Review.Status.choices):
            review.status = status
            review.save(update_fields=["status", "updated_at"])
            messages.success(request, "Avis mis à jour.")
        return redirect("superadmin:reviews")