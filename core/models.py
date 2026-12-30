from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    hometown = models.CharField(max_length=100, blank=True, null=True)
    college = models.CharField(max_length=100, blank=True, null=True)
    year = models.CharField(max_length=20, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    profile_pic = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    id_document = models.FileField(upload_to='id_documents/', blank=True, null=True, help_text="Upload Aadhaar or ID for hometown verification")
    is_hometown_verified = models.BooleanField(default=False, help_text="Checked by admin after verifying ID document")
    college_id_document = models.FileField(upload_to='college_ids/', blank=True, null=True, help_text="Upload College ID for verification")
    is_college_verified = models.BooleanField(default=False, help_text="Checked by admin or AI after verifying college ID")
    trust_score = models.IntegerField(default=0, help_text="Score based on peer endorsements")
    aadhaar_number = models.CharField(max_length=12, blank=True, null=True, unique=True, help_text="12-digit Aadhaar Number")
    is_aadhaar_verified = models.BooleanField(default=False, help_text="Simulated OTP verification status")
    college_email = models.EmailField(blank=True, null=True, unique=True, help_text="Official college email ending in .edu.in or .ac.in")

    def __str__(self):
        return self.user.username

    @property
    def avatar_url(self):
        """Return profile pic URL or a deterministic DiceBear avatar URL as fallback."""
        if self.profile_pic:
            return self.profile_pic.url
        return f"https://api.dicebear.com/7.x/initials/svg?seed={self.user.username}&backgroundColor=5046e4"


class AadhaarOTP(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='aadhaar_otp')
    aadhaar_number = models.CharField(max_length=12)
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"OTP for {self.user.username}"


class CollegeEmailOTP(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='college_otp')
    email = models.EmailField()
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"College OTP for {self.user.username}"


class Connection(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sent_requests")
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name="received_requests")
    status = models.CharField(max_length=20, default="Pending")
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.sender.username} -> {self.receiver.username} ({self.status})"


class DistrictRequest(models.Model):
    creator = models.ForeignKey(User, on_delete=models.CASCADE)
    district = models.CharField(max_length=100)
    description = models.TextField()
    accepted_by = models.ForeignKey(
        User,
        null=True,
        blank=True,
        related_name='accepted_requests',
        on_delete=models.SET_NULL
    )
    status = models.CharField(max_length=20, default="Open")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.creator.username} - {self.district} - {self.status}"


class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sent_messages")
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name="received_messages")
    content = models.TextField()
    timestamp = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.sender} to {self.receiver}"


class TravelPlan(models.Model):
    """A travel plan posted by a student offering to carry items on their journey."""
    STATUS_CHOICES = [('Open', 'Open'), ('Closed', 'Closed')]

    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='travel_plans')
    origin = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    travel_date = models.DateField()
    capacity_kg = models.DecimalField(max_digits=5, decimal_places=1, help_text="Capacity in kg")
    notes = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Open')
    accepted_by = models.ForeignKey(
        User,
        null=True,
        blank=True,
        related_name='accepted_travel_plans',
        on_delete=models.SET_NULL
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.creator.username}: {self.origin} → {self.destination} on {self.travel_date}"


class Notification(models.Model):
    """In-app notifications for connection requests, messages, etc."""
    NOTIF_TYPES = [
        ('connection_request', 'Connection Request'),
        ('connection_accepted', 'Connection Accepted'),
        ('new_message', 'New Message'),
        ('travel_plan', 'Travel Plan Update'),
    ]

    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_notifications')
    notif_type = models.CharField(max_length=30, choices=NOTIF_TYPES)
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification for {self.recipient.username}: {self.message}"


class CommunityPost(models.Model):
    POST_TYPES = (
        ('REQUEST', 'Help Request'),
        ('TRAVEL', 'Travel Plan'),
        ('EVENT', 'Event / Meetup'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="community_posts")
    district = models.CharField(max_length=100)
    post_type = models.CharField(max_length=10, choices=POST_TYPES, default='REQUEST')
    is_urgent = models.BooleanField(default=False)
    
    title = models.CharField(max_length=200)
    content = models.TextField()
    
    # Type-specific optional fields
    event_date = models.DateTimeField(blank=True, null=True, help_text="For EVENTS")
    travel_date = models.DateField(blank=True, null=True, help_text="For TRAVEL PLANS")
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.post_type}] {self.user.username} - {self.district}"


class Endorsement(models.Model):
    endorser = models.ForeignKey(User, on_delete=models.CASCADE, related_name="given_endorsements")
    endorsed = models.ForeignKey(User, on_delete=models.CASCADE, related_name="received_endorsements")
    message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('endorser', 'endorsed')

    def __str__(self):
        return f"{self.endorser.username} endorsed {self.endorsed.username}"