from django.db.models import Avg, Count

from apps.trips.models import Trip


def filter_trips(params):
    """Apply public search + sidebar filters/sort from a QueryDict or dict."""
    passengers = int(params.get("passengers") or 1)
    qs = Trip.search(
        params.get("origin"),
        params.get("destination"),
        params.get("date"),
        passengers,
    )
    qs = qs.select_related(
        "agency", "route", "route__origin", "route__destination", "bus"
    ).annotate(
        agency_avg=Avg("agency__reviews__rating"),
        agency_reviews=Count("agency__reviews", distinct=True),
    )

    agency = params.get("agency")
    if agency:
        qs = qs.filter(agency_id=agency)

    bus_type = params.get("bus_type")
    if bus_type:
        qs = qs.filter(bus__vehicle_type__icontains=bus_type)

    price_min = params.get("price_min")
    price_max = params.get("price_max")
    if price_min:
        qs = qs.filter(price__gte=price_min)
    if price_max:
        qs = qs.filter(price__lte=price_max)

    time_from = params.get("time_from")
    time_to = params.get("time_to")
    if time_from:
        qs = qs.filter(departure_time__gte=time_from)
    if time_to:
        qs = qs.filter(departure_time__lte=time_to)

    seats_min = params.get("seats_min")
    if seats_min:
        qs = qs.filter(available_seats__gte=int(seats_min))

    duration_max = params.get("duration_max")
    if duration_max:
        qs = qs.filter(route__estimated_duration_minutes__lte=int(duration_max))

    sort = params.get("sort") or "time"
    if sort == "price_asc":
        qs = qs.order_by("price", "departure_time")
    elif sort == "price_desc":
        qs = qs.order_by("-price", "departure_time")
    elif sort == "duration":
        qs = qs.order_by("route__estimated_duration_minutes", "price")
    elif sort == "rating":
        qs = qs.order_by("-agency_avg", "price")
    else:
        qs = qs.order_by("departure_date", "departure_time")
    return qs


def has_search_intent(params):
    """True when the user submitted a search (not just landing on /search/)."""
    return any(
        params.get(k)
        for k in (
            "origin",
            "destination",
            "date",
            "agency",
            "bus_type",
            "price_min",
            "price_max",
            "sort",
            "q",
        )
    )
