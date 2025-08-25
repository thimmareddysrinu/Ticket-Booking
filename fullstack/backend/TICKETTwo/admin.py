from django.contrib import admin
from .models import *
from .models import Bus, BusNumber, BusSeats


# ---------------- Seat Admin ----------------
@admin.register(TheatreSeat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ("theatre", "seat_label", "is_booked",
                    "booked_movie", "booked_show_time")

    def seat_label(self, obj):
        """Display row + column as seat number"""
        return f"{obj.row}{obj.column}"
    seat_label.short_description = "Seat"

    def is_booked(self, obj):
        """Seat is booked only if payment is completed"""
        return obj.bookings.filter(payment__status="Completed").exists()
    is_booked.boolean = True
    is_booked.short_description = "Booked?"

    def booked_movie(self, obj):
        """Show movie if seat has a completed booking"""
        booking = obj.bookings.filter(payment__status="Completed").first()
        return booking.show.movie.name if booking else "-"
    booked_movie.short_description = "Movie"

    def booked_show_time(self, obj):
        """Show showtime if seat has a completed booking"""
        booking = obj.bookings.filter(payment__status="Completed").first()
        if booking:
            return f"{booking.show.start_time} - {booking.show.end_time}"
        return "-"
    booked_show_time.short_description = "Show Time"


# ---------------- Inline for Ticket Booking ----------------
class TicketBookingInline(admin.TabularInline):
    model = TicketBooking
    extra = 0
    readonly_fields = ("user", "seat", "booking_time")
    can_delete = False


# ---------------- ShowTiming Admin ----------------
@admin.register(ShowTiming)
class ShowTimingAdmin(admin.ModelAdmin):
    list_display = ("movie", "theatre", "start_time", "end_time")
    inlines = [TicketBookingInline]

    def get_queryset(self, request):
        """Customize queryset if you want to exclude fully booked shows"""
        qs = super().get_queryset(request)
        return qs


# ---------------- Other Admins ----------------
@admin.register(CinemaTheatre)
class CinemaTheatreAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "state", "total_rows", "total_columns")


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("name", "release_date", "language", "genre")


@admin.register(TicketBooking)
class TicketBookingAdmin(admin.ModelAdmin):
    list_display = ("user", "movie", "show", "seat", "booking_time")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("booking", "amount", "payment_method",
                    "status", "payment_time")




admin.site.register(Bus)
admin.site.register(BusNumber)
admin.site.register(BusSeats)