from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('terms/', views.terms, name='terms'),

    # Auth
    path('register/', views.register, name='register'),
    path('accounts/login/', views.CustomLoginView.as_view(), name='login'),
    path('accounts/', include('django.contrib.auth.urls')),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Profile
    path('profile/', views.profile_view, name='profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('verify-aadhaar/', views.verify_aadhaar, name='verify_aadhaar'),
    path('verify-college/', views.verify_college_email, name='verify_college_email'),

    # Matches / Connections
    path('matches/', views.hometown_matches, name='matches'),
    path('send-request/<int:user_id>/', views.send_request, name='send_request'),
    path('incoming-requests/', views.incoming_requests, name='incoming_requests'),
    path('accept-request/<int:request_id>/', views.accept_request, name='accept_request'),
    path('reject-request/<int:request_id>/', views.reject_request, name='reject_request'),
    path('my-connections/', views.my_connections, name='my_connections'),
    path('outgoing-requests/', views.outgoing_requests, name='outgoing_requests'),
    path('cancel-request/<int:request_id>/', views.cancel_request, name='cancel_request'),
    path('endorse-user/<int:user_id>/', views.endorse_user, name='endorse_user'),

    # Search
    path('search/', views.search_students, name='search'),

    # Unified Community Board
    path('community/', views.community_board, name='community_board'),
    path('community/create/', views.create_community_post, name='create_community_post'),
    path('community/delete/<int:post_id>/', views.delete_community_post, name='delete_community_post'),

    # Chat
    path('chat/<int:user_id>/', views.chat_view, name='chat'),

    # Notifications
    path('notifications/', views.notifications, name='notifications'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)