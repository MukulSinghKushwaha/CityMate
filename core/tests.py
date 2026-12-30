"""
TDD Test Suite for CityMate - All features tested first before implementation.
"""
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
import datetime

from .models import Profile, Connection, DistrictRequest, Message, TravelPlan, Notification


class ProfileModelTest(TestCase):
    """Tests for Profile model including profile_pic field."""

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass123')

    def test_profile_created_via_signal(self):
        """Profile should be auto-created when user is created."""
        self.assertTrue(Profile.objects.filter(user=self.user).exists())

    def test_profile_str(self):
        """Profile __str__ should return username."""
        profile = Profile.objects.get(user=self.user)
        self.assertEqual(str(profile), 'testuser')

    def test_profile_has_profile_pic_field(self):
        """Profile model must have a profile_pic ImageField."""
        profile = Profile.objects.get(user=self.user)
        self.assertTrue(hasattr(profile, 'profile_pic'))

    def test_profile_pic_is_optional(self):
        """Profile pic should be nullable/blank."""
        profile = Profile.objects.get(user=self.user)
        self.assertIsNone(profile.profile_pic.name or None)

    def test_profile_can_save_fields(self):
        """Profile fields should save correctly."""
        profile = Profile.objects.get(user=self.user)
        profile.hometown = 'Delhi'
        profile.college = 'JNU'
        profile.year = '2026'
        profile.bio = 'Test bio'
        profile.save()
        updated = Profile.objects.get(user=self.user)
        self.assertEqual(updated.hometown, 'Delhi')
        self.assertEqual(updated.college, 'JNU')


class TravelPlanModelTest(TestCase):
    """Tests for TravelPlan model."""

    def setUp(self):
        self.user = User.objects.create_user(username='traveler', password='pass123')
        self.other = User.objects.create_user(username='other', password='pass123')
        self.profile = Profile.objects.get(user=self.user)
        self.profile.hometown = 'Agra'
        self.profile.save()

    def test_create_travel_plan(self):
        """Should be able to create a TravelPlan."""
        plan = TravelPlan.objects.create(
            creator=self.user,
            origin='Agra',
            destination='Delhi',
            travel_date=datetime.date(2026, 4, 1),
            capacity_kg=5.0,
            notes='Traveling by train',
        )
        self.assertEqual(plan.creator, self.user)
        self.assertEqual(plan.destination, 'Delhi')

    def test_travel_plan_str(self):
        """TravelPlan __str__ should be readable."""
        plan = TravelPlan.objects.create(
            creator=self.user,
            origin='Agra',
            destination='Delhi',
            travel_date=datetime.date(2026, 4, 1),
            capacity_kg=5.0,
        )
        self.assertIn('traveler', str(plan))
        self.assertIn('Delhi', str(plan))

    def test_travel_plan_status_default(self):
        """Default status should be 'Open'."""
        plan = TravelPlan.objects.create(
            creator=self.user,
            origin='Agra',
            destination='Delhi',
            travel_date=datetime.date(2026, 4, 1),
            capacity_kg=3.0,
        )
        self.assertEqual(plan.status, 'Open')

    def test_travel_plan_accepts_request(self):
        """Another user should be able to attach to a travel plan."""
        plan = TravelPlan.objects.create(
            creator=self.user,
            origin='Agra',
            destination='Delhi',
            travel_date=datetime.date(2026, 4, 1),
            capacity_kg=3.0,
        )
        plan.accepted_by = self.other
        plan.status = 'Closed'
        plan.save()
        self.assertEqual(plan.accepted_by, self.other)


class NotificationModelTest(TestCase):
    """Tests for Notification model."""

    def setUp(self):
        self.user = User.objects.create_user(username='notif_user', password='pass123')
        self.sender = User.objects.create_user(username='notif_sender', password='pass123')

    def test_create_notification(self):
        """Should be able to create a Notification."""
        notif = Notification.objects.create(
            recipient=self.user,
            sender=self.sender,
            notif_type='connection_request',
            message='notif_sender sent you a friend request',
        )
        self.assertEqual(notif.recipient, self.user)
        self.assertFalse(notif.is_read)

    def test_notification_str(self):
        notif = Notification.objects.create(
            recipient=self.user,
            sender=self.sender,
            notif_type='connection_accepted',
            message='Your request was accepted',
        )
        self.assertIn('notif_user', str(notif))

    def test_notification_is_unread_by_default(self):
        notif = Notification.objects.create(
            recipient=self.user,
            sender=self.sender,
            notif_type='new_message',
            message='You have a new message',
        )
        self.assertFalse(notif.is_read)


class ViewTests(TestCase):
    """Tests for all existing and new views."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='viewuser', password='pass123')
        self.other = User.objects.create_user(username='viewother', password='pass123')
        profile = Profile.objects.get(user=self.user)
        profile.hometown = 'Lucknow'
        profile.save()
        profile2 = Profile.objects.get(user=self.other)
        profile2.hometown = 'Lucknow'
        profile2.save()

    def test_home_page_loads(self):
        """Home page should load with status 200."""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    def test_register_page_loads(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('dashboard'))
        self.assertNotEqual(response.status_code, 200)

    def test_dashboard_loads_for_authenticated_user(self):
        self.client.login(username='viewuser', password='pass123')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_profile_view_loads(self):
        self.client.login(username='viewuser', password='pass123')
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 200)

    def test_edit_profile_view_loads(self):
        self.client.login(username='viewuser', password='pass123')
        response = self.client.get(reverse('edit_profile'))
        self.assertEqual(response.status_code, 200)

    def test_matches_view_loads(self):
        self.client.login(username='viewuser', password='pass123')
        response = self.client.get(reverse('matches'))
        self.assertEqual(response.status_code, 200)

    def test_send_request_creates_connection(self):
        self.client.login(username='viewuser', password='pass123')
        response = self.client.post(reverse('send_request', args=[self.other.id]))
        self.assertEqual(Connection.objects.filter(sender=self.user, receiver=self.other).count(), 1)

    def test_incoming_requests_view_loads(self):
        self.client.login(username='viewuser', password='pass123')
        response = self.client.get(reverse('incoming_requests'))
        self.assertEqual(response.status_code, 200)

    def test_my_connections_view_loads(self):
        self.client.login(username='viewuser', password='pass123')
        response = self.client.get(reverse('my_connections'))
        self.assertEqual(response.status_code, 200)

    def test_district_feed_loads(self):
        self.client.login(username='viewuser', password='pass123')
        response = self.client.get(reverse('district_feed'))
        self.assertEqual(response.status_code, 200)

    def test_search_view_loads(self):
        self.client.login(username='viewuser', password='pass123')
        response = self.client.get(reverse('search'))
        self.assertEqual(response.status_code, 200)

    def test_travel_plans_view_loads(self):
        """Travel plans feed should be accessible."""
        self.client.login(username='viewuser', password='pass123')
        response = self.client.get(reverse('travel_feed'))
        self.assertEqual(response.status_code, 200)

    def test_create_travel_plan_view_loads(self):
        self.client.login(username='viewuser', password='pass123')
        response = self.client.get(reverse('create_travel_plan'))
        self.assertEqual(response.status_code, 200)

    def test_create_travel_plan_post(self):
        self.client.login(username='viewuser', password='pass123')
        response = self.client.post(reverse('create_travel_plan'), {
            'origin': 'Lucknow',
            'destination': 'Delhi',
            'travel_date': '2026-04-10',
            'capacity_kg': '5',
            'notes': 'Will be there by 6pm',
        })
        self.assertEqual(TravelPlan.objects.filter(creator=self.user).count(), 1)

    def test_notifications_view_loads(self):
        """Notifications dropdown mark-all-read view."""
        self.client.login(username='viewuser', password='pass123')
        response = self.client.get(reverse('notifications'))
        self.assertEqual(response.status_code, 200)

    def test_unread_notification_count_in_context(self):
        """Dashboard should include unread notification count."""
        Notification.objects.create(
            recipient=self.user,
            sender=self.other,
            notif_type='connection_request',
            message='Test notification',
        )
        self.client.login(username='viewuser', password='pass123')
        response = self.client.get(reverse('dashboard'))
        self.assertIn('unread_count', response.context)
        self.assertEqual(response.context['unread_count'], 1)

    def test_send_request_creates_notification(self):
        """Sending a connection request should create a notification for receiver."""
        self.client.login(username='viewuser', password='pass123')
        self.client.post(reverse('send_request', args=[self.other.id]))
        self.assertEqual(
            Notification.objects.filter(recipient=self.other, notif_type='connection_request').count(), 1
        )

    def test_accept_request_creates_notification(self):
        """Accepting connection should create notification for original sender."""
        conn = Connection.objects.create(sender=self.user, receiver=self.other, status='Pending')
        self.client.login(username='viewother', password='pass123')
        self.client.post(reverse('accept_request', args=[conn.id]))
        self.assertEqual(
            Notification.objects.filter(recipient=self.user, notif_type='connection_accepted').count(), 1
        )

    def test_chat_view_only_for_connected_users(self):
        """Chat should redirect if users are not connected."""
        self.client.login(username='viewuser', password='pass123')
        response = self.client.get(reverse('chat', args=[self.other.id]))
        self.assertRedirects(response, reverse('my_connections'))

    def test_chat_view_loads_for_connected_users(self):
        """Chat should work if users are connected."""
        Connection.objects.create(sender=self.user, receiver=self.other, status='Accepted')
        self.client.login(username='viewuser', password='pass123')
        response = self.client.get(reverse('chat', args=[self.other.id]))
        self.assertEqual(response.status_code, 200)

    def test_edit_profile_save(self):
        """Edit profile should save changes."""
        self.client.login(username='viewuser', password='pass123')
        self.client.post(reverse('edit_profile'), {
            'hometown': 'Kanpur',
            'college': 'MNNIT',
            'year': '2026',
            'bio': 'Updated bio',
        })
        profile = Profile.objects.get(user=self.user)
        self.assertEqual(profile.hometown, 'Kanpur')

    def test_cancel_request_removes_connection(self):
        """Canceling a pending request should delete the connection."""
        conn = Connection.objects.create(sender=self.user, receiver=self.other, status='Pending')
        self.client.login(username='viewuser', password='pass123')
        self.client.post(reverse('cancel_request', args=[conn.id]))
        self.assertFalse(Connection.objects.filter(id=conn.id).exists())
