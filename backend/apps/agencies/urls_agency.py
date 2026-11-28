from django.urls import path

from apps.agencies.views import (
    AgencyDashboardView,
    AgencyPartnershipsView,
    AgencySettingsView,
    AgencyStaffCreateView,
    AgencyStaffListView,
)
from apps.bookings.views_agency import AgencyBookingListView
from apps.boarding.views_agency import BoardingScanView
from apps.cash_register.views_agency import CashHistoryView, CashRegisterView
from apps.destinations.views_agency import AgencyDestinationListView
from apps.drivers.views_agency import AgencyDriverListView
from apps.finance.views_agency import AgencyFinanceView
from apps.fleet.views_agency import AgencyBusListView
from apps.offline_sync.views_agency import BoardingDevicesView
from apps.reviews.views import AgencyReviewsView
from apps.routes.views_agency import AgencyRouteListView
from apps.sales.views_agency import AgencySalesHistoryView, CounterSaleView
from apps.trips.views_agency import AgencyTripCalendarView, AgencyTripListView

app_name = "agency"

urlpatterns = [
    path("", AgencyDashboardView.as_view(), name="dashboard"),
    # Exploitation
    path("destinations/", AgencyDestinationListView.as_view(), name="destinations"),
    path("routes/", AgencyRouteListView.as_view(), name="routes"),
    path("trips/", AgencyTripListView.as_view(), name="trips"),
    path("trips/calendar/", AgencyTripCalendarView.as_view(), name="trips_calendar"),
    path("fleet/", AgencyBusListView.as_view(), name="fleet"),
    path("drivers/", AgencyDriverListView.as_view(), name="drivers"),
    # Commercial
    path("counter/", CounterSaleView.as_view(), name="counter"),
    path("bookings/", AgencyBookingListView.as_view(), name="bookings"),
    path("sales/", AgencySalesHistoryView.as_view(), name="sales_history"),
    # Operations
    path("boarding/", BoardingScanView.as_view(), name="boarding"),
    path("devices/", BoardingDevicesView.as_view(), name="devices"),
    # Finances
    path("finance/", AgencyFinanceView.as_view(), name="finance"),
    path("cash/", CashRegisterView.as_view(), name="cash"),
    path("cash/history/", CashHistoryView.as_view(), name="cash_history"),
    # Partnerships
    path("partnerships/", AgencyPartnershipsView.as_view(), name="partnerships"),
    # Reputation
    path("reviews/", AgencyReviewsView.as_view(), name="reviews"),
    # Config / personnel
    path("staff/", AgencyStaffListView.as_view(), name="staff"),
    path("staff/create/", AgencyStaffCreateView.as_view(), name="staff_create"),
    path("settings/", AgencySettingsView.as_view(), name="settings"),
]