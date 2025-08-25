from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.auth.models import User
from django.db import models

# Create your models here.
from uuid import uuid4
from django.db import models
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

User = get_user_model()


# ----------------------   Cinema Model start    ------------------------

class CinemaTheatre(models.Model):
    name = models.CharField(max_length=100)
    street = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    total_rows = models.PositiveIntegerField(
        default=5)   # number of rows (numbers)
    total_columns = models.PositiveIntegerField(
        default=10)  # number of columns (alphabets)

    def __str__(self):
        return f"{self.name} - {self.city}"


class Movie(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    release_date = models.DateField()
    duration = models.DurationField()
    language = models.CharField(max_length=50)
    genre = models.CharField(max_length=50,choices=[
        ('Action', 'Action'),
        ('Comedy', 'Comedy'),
        ('Drama', 'Drama'),
        ('Horror', 'Horror'),
        ('Romance', 'Romance'),
        ('Sci-Fi', 'Sci-Fi'),
        ('Thriller', 'Thriller'),
    ])

    def __str__(self):
        return self.name


class ShowTiming(models.Model):
    theatre = models.ForeignKey(
        CinemaTheatre, on_delete=models.CASCADE, related_name="shows")
    movie = models.ForeignKey(
        Movie, on_delete=models.CASCADE, related_name="shows")
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()

    def __str__(self):
        return f"{self.movie.name} at {self.theatre.name} - {self.start_time}"


class TheatreSeat(models.Model):
    theatre = models.ForeignKey(
        CinemaTheatre, on_delete=models.CASCADE, related_name="seats")
    row = models.CharField(max_length=5)  # alphabet row (A,B,C…)
    column = models.PositiveIntegerField()  # numeric column (1,2,3…)

    class Meta:
        unique_together = ("theatre", "row", "column")
        ordering = ["row", "column"]

    def __str__(self):
        return f"{self.row}{self.column}"


class TicketBooking(models.Model):
    movie = models.ForeignKey(
        Movie, on_delete=models.CASCADE, related_name="bookings")
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="bookings")
    show = models.ForeignKey(
        ShowTiming, on_delete=models.CASCADE, related_name="bookings")
    seat = models.ForeignKey(
        TheatreSeat, on_delete=models.CASCADE, related_name="bookings")
    booking_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("show", "seat")  # prevent double booking

    def __str__(self):
        return f"Booking {self.user.username} - {self.movie.name} - {self.seat}"


# class Payment(models.Model):
#     booking = models.OneToOneField(
#         TicketBooking, on_delete=models.CASCADE, related_name="payment")
#     amount = models.DecimalField(max_digits=10, decimal_places=2)
#     payment_time = models.DateTimeField(auto_now_add=True)
#     payment_method = models.CharField(max_length=50,choices=[
#         ('UPI', 'UPI'),
#         ('CREDIT_CARD', 'CREDIT_CARD'),
#         ('DEBIT_CARD', 'DEBIT_CARD'),
#         ('NET_BANKING', 'NET_BANKING')
#     ])
#     status = models.CharField(
#         max_length=50,
#         choices=[("Pending", "Pending"), ("Completed",
#                                           "Completed"), ("Failed", "Failed")],
#         default="Pending"
#     )

#     def __str__(self):
#         return f"Payment {self.status} - {self.amount}"


class Payment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(
        max_length=50,
        choices=[
            ('CREDIT_CARD', 'Credit Card'),
            ('DEBIT_CARD', 'Debit Card'),
            ('UPI', 'UPI'),
            ('NET_BANKING', 'Net Banking'),
            ('CASH', 'Cash'),
        ],
    )
    status = models.CharField(
        max_length=20,
        choices=[('PENDING', 'Pending'), ('COMPLETED',
                                          'Completed'), ('FAILED', 'Failed')],
        default='PENDING'
    )
    payment_time = models.DateTimeField(auto_now_add=True)

    # ✅ Generic relation (works for Cinema, Bus, Train, Hotel, Trip, etc.)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    booking = GenericForeignKey("content_type", "object_id")

    def __str__(self):
        return f"Payment {self.id} - {self.user.username} - {self.amount} ({self.status})"

# ---------------------- Auto Generate Seats ------------------------

@receiver(post_save, sender=CinemaTheatre)
def create_seats_for_theatre(sender, instance, created, **kwargs):
    """Auto generate seats when a theatre is created"""
    if created and not instance.seats.exists():
        for r in range(instance.total_rows):
            row_letter=chr(65 +r)  # rows as numbers
            for c in range(1,instance.total_columns +1):  # columns as alphabets
                  # A=65 in ASCII
                TheatreSeat.objects.create(theatre=instance, row=row_letter, column=c)






# ----------------------  Bus Model start    ------------------------
class Bus(models.Model):
    BUS_TYPE_CHOICES = [
        ('SLEEPER', 'Sleeper'),
        ('SEMI_SLEEPER', 'Semi-Sleeper'),
        ('AC', 'AC'),
        ('NON_AC', 'Non-AC'),
    ]

    name = models.CharField(max_length=100)
    bus_type = models.CharField(
        max_length=20, choices=BUS_TYPE_CHOICES, default='SLEEPER')

    def __str__(self):
        return f"{self.name} - {self.bus_type}"


class BusNumber(models.Model):
    # ONE BusNumber per Bus; change to ForeignKey if a bus can have multiple numbers
    bus = models.OneToOneField(Bus, on_delete=models.CASCADE, related_name="bus_number")
    Bus_number = models.CharField(max_length=10)  # e.g. AP12AB3456
    Total_number_of_seats = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Bus Number: {self.Bus_number} - {self.bus.name} (seats: {self.Total_number_of_seats})"


class BusSeats(models.Model):
    # IMPORTANT: FK name is bus_number (points to BusNumber). Do NOT call this 'bus_name'
    bus_number = models.ForeignKey(BusNumber, on_delete=models.CASCADE, related_name="seats")
    seat_number = models.CharField(max_length=10)  # e.g. A1, A2, B1...

    class Meta:
        unique_together = ("bus_number", "seat_number")
        ordering = ["seat_number"]

    def __str__(self):
        return f"Seat {self.seat_number} - {self.bus_number.Bus_number}"


# ---------------------- Auto Create Seats ------------------------
@receiver(post_save, sender=BusNumber)
def create_bus_seats(sender, instance: BusNumber, created, **kwargs):
    """
    Auto-create seats when a BusNumber is created.
    Seat naming pattern: A1, A2, A3, A4, B1, B2, ...
    """
    if not created:
        return

    total = instance.Total_number_of_seats or 0
    if total <= 0:
        return

    seats_per_row = 4  # adjust to your layout
    rows_needed = (total + seats_per_row - 1) // seats_per_row

    bulk = []
    count = 0
    for r in range(rows_needed):                   # 0..rows-1
        row_letter = chr(65 + r)                  # 'A', 'B', ...
        for c in range(1, seats_per_row + 1):     # 1..4
            if count >= total:
                break
            label = f"{row_letter}{c}"            # e.g. A1
            bulk.append(BusSeats(bus_number=instance, seat_number=label))
            count += 1

    BusSeats.objects.bulk_create(bulk, ignore_conflicts=True)


class BusTicketBooking(models.Model):
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name="bookings")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="bus_bookings")
    seat = models.ForeignKey(BusSeats, on_delete=models.CASCADE, related_name="bus_bookings")
    booking_time = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=[
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
    ], default='PENDING')

    class Meta:
        unique_together = ("bus", "seat")  # prevent double booking

    def __str__(self):
        return f"Bus Booking {self.user.username} - {self.bus.name} - {self.seat}"
