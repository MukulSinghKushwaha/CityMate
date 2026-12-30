from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login
from django.contrib.auth.views import LoginView
from .models import Profile, Connection, Message, DistrictRequest, TravelPlan, Notification, CommunityPost, Endorsement, AadhaarOTP, CollegeEmailOTP
from .forms import ProfileForm, DistrictRequestForm, TravelPlanForm, CommunityPostForm, EndorsementForm
from django.db.models import Q
import random
from django.core.mail import send_mail
from django.conf import settings
import pytesseract
from PIL import Image


# ─────────────────────────────────────────────────────────
# Helper: Inject unread notification count into every view
# ─────────────────────────────────────────────────────────
def get_base_context(request):
    """Returns a context dict with unread notification count."""
    if request.user.is_authenticated:
        unread_count = Notification.objects.filter(
            recipient=request.user, is_read=False
        ).count()
        return {'unread_count': unread_count}
    return {}


# ─────────────────────────────────────────────────────────
# Auth Views
# ─────────────────────────────────────────────────────────
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})

class CustomLoginView(LoginView):
    def form_valid(self, form):
        response = super().form_valid(form)
        remember_me = self.request.POST.get('remember_me')
        if not remember_me:
            # Expire session at browser close
            self.request.session.set_expiry(0)
        else:
            # Persist for 2 weeks (Django's default SESSION_COOKIE_AGE)
            self.request.session.set_expiry(1209600)
        return response

def home(request):
    return render(request, 'index.html')

def terms(request):
    return render(request, 'terms.html')


# ─────────────────────────────────────────────────────────
# Dashboard
# ─────────────────────────────────────────────────────────
@login_required
def dashboard(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    
    # Force new users to complete profile details first
    if not profile.hometown or not profile.college:
        from django.contrib import messages
        messages.info(request, "Please complete your profile details first!")
        return redirect('edit_profile')

    total_matches = Profile.objects.filter(
        hometown__iexact=profile.hometown
    ).exclude(user=request.user).count()

    recent_notifications = Notification.objects.filter(
        recipient=request.user
    )[:5]
    
    my_active_posts = CommunityPost.objects.filter(user=request.user).order_by('-created_at')
    
    recent_community_posts = CommunityPost.objects.filter(
        district=profile.hometown
    ).exclude(user=request.user).order_by('-created_at')[:3]

    ctx = get_base_context(request)
    ctx.update({
        'profile': profile,
        'total_matches': total_matches,
        'recent_notifications': recent_notifications,
        'my_active_posts': my_active_posts,
        'recent_community_posts': recent_community_posts,
    })
    return render(request, 'dashboard.html', ctx)


# ─────────────────────────────────────────────────────────
# Profile Views
# ─────────────────────────────────────────────────────────
@login_required
def verify_aadhaar(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    
    if profile.is_aadhaar_verified:
        from django.contrib import messages
        messages.success(request, "Your Hometown is already verified.")
        return redirect('edit_profile')
        
    ctx = get_base_context(request)
    ctx['show_manual'] = False
    
    if request.method == 'POST':
        action = request.POST.get('action')
        from django.contrib import messages
        
        if action == 'ocr_verify':
            if 'aadhaar_image' in request.FILES:
                image_file = request.FILES['aadhaar_image']
                
                # Save the image for record
                profile.id_document = image_file
                profile.save()
                
                try:
                    img = Image.open(image_file)
                    text = pytesseract.image_to_string(img).lower()
                    hometown = profile.hometown.lower() if profile.hometown else ""
                    
                    if hometown and hometown in text:
                        profile.is_aadhaar_verified = True
                        profile.is_hometown_verified = True
                        profile.save()
                        messages.success(request, "Success! We verified your hometown from the uploaded ID.")
                        return redirect('edit_profile')
                    else:
                        messages.error(request, f"We couldn't clearly read '{profile.hometown}' from the image. Please upload a clearer image, or submit it for manual review.")
                        ctx['show_manual'] = True
                        
                except Exception as e:
                    print("OCR Exception:", e)
                    messages.error(request, "OCR Processing failed. You can submit the document for manual review.")
                    ctx['show_manual'] = True
            else:
                messages.error(request, "Please upload an image of your Aadhaar.")
                
        elif action == 'manual_upload':
            if 'aadhaar_image' in request.FILES:
                profile.id_document = request.FILES['aadhaar_image']
                profile.save()
            messages.success(request, "Document uploaded! An admin will review it shortly.")
            return redirect('edit_profile')
            
    return render(request, 'verify_aadhaar.html', ctx)

@login_required
def verify_college_email(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    
    if profile.is_college_verified and profile.college_email:
        from django.contrib import messages
        messages.success(request, "Your College Email is already verified.")
        return redirect('edit_profile')
        
    otp_record = CollegeEmailOTP.objects.filter(user=request.user).first()
    
    if request.method == 'POST':
        action = request.POST.get('action')
        from django.contrib import messages
        
        if action == 'send_otp':
            email = request.POST.get('email', '').strip().lower()
            
            # Block common free email providers to force official college/org domains
            blocked_domains = [
                'gmail.com', 'yahoo.com', 'yahoo.in', 'outlook.com', 'hotmail.com', 
                'icloud.com', 'protonmail.com', 'proton.me', 'rediffmail.com', 'mail.com', 'aol.com'
            ]
            domain = email.split('@')[-1] if '@' in email else ''
            
            if domain in blocked_domains or not domain:
                messages.error(request, "Please enter your official college email. Personal emails (Gmail, Yahoo, etc.) are not allowed.")
            elif Profile.objects.filter(college_email=email).exclude(user=request.user).exists():
                messages.error(request, "This email is already linked to another account.")
            else:
                real_otp = str(random.randint(100000, 999999))
                if otp_record:
                    otp_record.email = email
                    otp_record.otp = real_otp
                    otp_record.save()
                else:
                    otp_record = CollegeEmailOTP.objects.create(user=request.user, email=email, otp=real_otp)
                
                # Send the real email
                subject = "CityMate - Your College Verification OTP"
                message = f"Hello {request.user.username},\n\nYour OTP for College Verification is: {real_otp}\n\nPlease do not share this with anyone."
                try:
                    send_mail(
                        subject,
                        message,
                        settings.EMAIL_HOST_USER or 'noreply@citymate.com',
                        [email],
                        fail_silently=False,
                    )
                    messages.success(request, f"An OTP has been sent to {email}. Please check your inbox.")
                except Exception as e:
                    print(e)
                    messages.error(request, "Failed to send email. Ensure EMAIL_HOST_USER is set in your .env file.")
                
                return redirect('verify_college_email')
                
        elif action == 'verify_otp':
            entered_otp = request.POST.get('otp', '').strip()
            if otp_record and otp_record.otp == entered_otp:
                # Check one more time before saving
                if Profile.objects.filter(college_email=otp_record.email).exclude(user=request.user).exists():
                    messages.error(request, "This email is already linked to another account.")
                    otp_record.delete()
                    return redirect('verify_college_email')
                    
                profile.college_email = otp_record.email
                profile.is_college_verified = True
                try:
                    profile.save()
                    otp_record.delete()
                    messages.success(request, "College Email verified successfully!")
                    return redirect('edit_profile')
                except Exception as e:
                    messages.error(request, "An error occurred while saving your profile.")
            else:
                messages.error(request, "Invalid OTP. Please try again.")
                
    ctx = get_base_context(request)
    ctx['has_otp'] = otp_record is not None
    ctx['otp_email'] = otp_record.email if otp_record else ''
    return render(request, 'verify_college.html', ctx)


@login_required
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    ctx = get_base_context(request)
    ctx['profile'] = profile
    return render(request, 'profile.html', ctx)


@login_required
def edit_profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile)
    ctx = get_base_context(request)
    ctx['form'] = form
    return render(request, 'edit_profile.html', ctx)


# ─────────────────────────────────────────────────────────
# Matching & Connections
# ─────────────────────────────────────────────────────────
@login_required
def hometown_matches(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    
    if not profile.hometown:
        matches = Profile.objects.none()
    else:
        matches = Profile.objects.filter(
            hometown__iexact=profile.hometown
        ).exclude(user=request.user)

    match_list = []
    for match in matches:
        connection = (
            Connection.objects.filter(sender=request.user, receiver=match.user).first()
            or Connection.objects.filter(sender=match.user, receiver=request.user).first()
        )
        match_list.append({
            'profile': match,
            'status': connection.status if connection else None
        })

    ctx = get_base_context(request)
    ctx['match_list'] = match_list
    return render(request, 'matches.html', ctx)


@login_required
def send_request(request, user_id):
    if request.method == "POST":
        receiver = User.objects.get(id=user_id)
        if receiver != request.user:
            existing = Connection.objects.filter(sender=request.user, receiver=receiver).exists()
            reverse_req = Connection.objects.filter(sender=receiver, receiver=request.user).exists()
            if not existing and not reverse_req:
                Connection.objects.create(
                    sender=request.user,
                    receiver=receiver,
                    status="Pending"
                )
                Notification.objects.create(
                    recipient=receiver,
                    sender=request.user,
                    notif_type='connection_request',
                    message=f"{request.user.username} sent you a connection request.",
                )
    return redirect('matches')


@login_required
def incoming_requests(request):
    requests = Connection.objects.filter(receiver=request.user, status="Pending")
    ctx = get_base_context(request)
    ctx['requests'] = requests
    return render(request, 'incoming_requests.html', ctx)


@login_required
def accept_request(request, request_id):
    connection = Connection.objects.get(id=request_id)
    if connection.receiver == request.user:
        connection.status = "Accepted"
        connection.save()
        Notification.objects.create(
            recipient=connection.sender,
            sender=request.user,
            notif_type='connection_accepted',
            message=f"{request.user.username} accepted your connection request.",
        )
    return redirect('incoming_requests')


@login_required
def reject_request(request, request_id):
    connection = Connection.objects.get(id=request_id)
    if connection.receiver == request.user:
        connection.status = "Rejected"
        connection.save()
    return redirect('incoming_requests')


@login_required
def my_connections(request):
    connections = (
        Connection.objects.filter(status="Accepted", sender=request.user)
        | Connection.objects.filter(status="Accepted", receiver=request.user)
    )
    connection_users = []
    for connection in connections:
        if connection.sender == request.user:
            connection_users.append(connection.receiver)
        else:
            connection_users.append(connection.sender)

    ctx = get_base_context(request)
    ctx['connection_users'] = connection_users
    return render(request, 'my_connections.html', ctx)


@login_required
def outgoing_requests(request):
    requests = Connection.objects.filter(sender=request.user, status="Pending")
    ctx = get_base_context(request)
    ctx['requests'] = requests
    return render(request, 'outgoing_requests.html', ctx)


@login_required
def cancel_request(request, request_id):
    connection = Connection.objects.get(id=request_id)
    if connection.sender == request.user and connection.status == "Pending":
        connection.delete()
    return redirect('outgoing_requests')


@login_required
def search_students(request):
    results = None
    if request.method == "POST":
        hometown = request.POST.get("hometown", "")
        college = request.POST.get("college", "")
        year = request.POST.get("year", "")
        qs = Profile.objects.exclude(user=request.user)
        if hometown:
            qs = qs.filter(hometown__icontains=hometown)
        if college:
            qs = qs.filter(college__icontains=college)
        if year:
            qs = qs.filter(year__icontains=year)
        results = qs

    ctx = get_base_context(request)
    ctx['results'] = results
    return render(request, 'search.html', ctx)


# ─────────────────────────────────────────────────────────
# District Request Feature
# ─────────────────────────────────────────────────────────
@login_required
def create_district_request(request):
    profile = request.user.profile
    if request.method == "POST":
        form = DistrictRequestForm(request.POST)
        if form.is_valid():
            district_request = form.save(commit=False)
            district_request.creator = request.user
            district_request.district = profile.hometown
            district_request.save()
            return redirect('district_feed')
    else:
        form = DistrictRequestForm()
    ctx = get_base_context(request)
    ctx['form'] = form
    return render(request, 'create_district_request.html', ctx)


@login_required
def district_feed(request):
    profile = request.user.profile
    requests = DistrictRequest.objects.filter(
        district__iexact=profile.hometown
    ).order_by('-created_at')
    ctx = get_base_context(request)
    ctx['requests'] = requests
    return render(request, 'district_feed.html', ctx)


@login_required
def accept_district_request(request, request_id):
    if request.method == "POST":
        district_request = DistrictRequest.objects.get(id=request_id)
        if district_request.status == "Open" and district_request.creator != request.user:
            district_request.status = "Closed"
            district_request.accepted_by = request.user
            district_request.save()
            existing = (
                Connection.objects.filter(sender=district_request.creator, receiver=request.user).exists()
                or Connection.objects.filter(sender=request.user, receiver=district_request.creator).exists()
            )
            if not existing:
                Connection.objects.create(
                    sender=district_request.creator,
                    receiver=request.user,
                    status="Accepted"
                )
    return redirect('district_feed')


@login_required
def my_district_requests(request):
    my_requests = DistrictRequest.objects.filter(creator=request.user).order_by('-created_at')
    ctx = get_base_context(request)
    ctx['my_requests'] = my_requests
    return render(request, 'my_district_requests.html', ctx)


@login_required
def delete_district_request(request, request_id):
    district_request = DistrictRequest.objects.get(id=request_id)
    if district_request.creator == request.user and district_request.status == "Open":
        district_request.delete()
    return redirect('my_district_requests')


# ─────────────────────────────────────────────────────────
# Chat
# ─────────────────────────────────────────────────────────
@login_required
def chat_view(request, user_id):
    other_user = User.objects.get(id=user_id)
    connected = (
        Connection.objects.filter(sender=request.user, receiver=other_user, status="Accepted").exists()
        or Connection.objects.filter(sender=other_user, receiver=request.user, status="Accepted").exists()
    )
    if not connected:
        return redirect('my_connections')

    if request.method == "POST":
        message_text = request.POST.get("message")
        if message_text:
            Message.objects.create(
                sender=request.user,
                receiver=other_user,
                content=message_text
            )

    chat_messages = (
        Message.objects.filter(sender=request.user, receiver=other_user)
        | Message.objects.filter(sender=other_user, receiver=request.user)
    ).order_by('timestamp')

    ctx = get_base_context(request)
    ctx['other_user'] = other_user
    ctx['chat_messages'] = chat_messages
    return render(request, 'chat.html', ctx)


# ─────────────────────────────────────────────────────────
# Travel Plans Feature
# ─────────────────────────────────────────────────────────
@login_required
def travel_feed(request):
    """Show all open travel plans from the same hometown."""
    profile, _ = Profile.objects.get_or_create(user=request.user)
    plans = TravelPlan.objects.filter(
        status='Open'
    ).order_by('-created_at')
    ctx = get_base_context(request)
    ctx['plans'] = plans
    ctx['profile'] = profile
    return render(request, 'travel_feed.html', ctx)


@login_required
def create_travel_plan(request):
    if request.method == "POST":
        form = TravelPlanForm(request.POST)
        if form.is_valid():
            plan = form.save(commit=False)
            plan.creator = request.user
            plan.save()
            return redirect('travel_feed')
    else:
        form = TravelPlanForm()
    ctx = get_base_context(request)
    ctx['form'] = form
    return render(request, 'create_travel_plan.html', ctx)


@login_required
def accept_travel_plan(request, plan_id):
    if request.method == "POST":
        plan = TravelPlan.objects.get(id=plan_id)
        if plan.status == 'Open' and plan.creator != request.user:
            plan.status = 'Closed'
            plan.accepted_by = request.user
            plan.save()
    return redirect('travel_feed')


@login_required
def my_travel_plans(request):
    plans = TravelPlan.objects.filter(creator=request.user).order_by('-created_at')
    ctx = get_base_context(request)
    ctx['plans'] = plans
    return render(request, 'my_travel_plans.html', ctx)


@login_required
def delete_travel_plan(request, plan_id):
    plan = TravelPlan.objects.get(id=plan_id)
    if plan.creator == request.user and plan.status == 'Open':
        plan.delete()
    return redirect('my_travel_plans')


# ─────────────────────────────────────────────────────────
# Notifications
# ─────────────────────────────────────────────────────────
@login_required
def notifications(request):
    notifs = Notification.objects.filter(recipient=request.user)
    notifs.update(is_read=True)
    ctx = get_base_context(request)
    ctx['notifs'] = notifs
    return render(request, 'notifications.html', ctx)

# ─────────────────────────────────────────────────────────
# Unified Community Board
# ─────────────────────────────────────────────────────────
@login_required
def community_board(request):
    filter_type = request.GET.get('type', 'ALL')
    
    profile = getattr(request.user, 'profile', None)
    if profile and profile.hometown:
        posts = CommunityPost.objects.filter(district=profile.hometown)
    else:
        posts = CommunityPost.objects.none()
        
    if filter_type != 'ALL':
        if filter_type == 'URGENT':
            posts = posts.filter(is_urgent=True)
        else:
            posts = posts.filter(post_type=filter_type)
            
    ctx = get_base_context(request)
    ctx['posts'] = posts
    ctx['filter_type'] = filter_type
    return render(request, 'community_board.html', ctx)

@login_required
def delete_community_post(request, post_id):
    from django.shortcuts import get_object_or_404
    from django.contrib import messages
    post = get_object_or_404(CommunityPost, id=post_id, user=request.user)
    if request.method == "POST":
        post.delete()
        messages.success(request, "Your post was deleted successfully.")
    return redirect('community_board')

@login_required
def create_community_post(request):
    profile = getattr(request.user, 'profile', None)
    if request.method == "POST":
        form = CommunityPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.district = profile.hometown if profile else "Unknown"
            post.save()
            return redirect('community_board')
    else:
        form = CommunityPostForm()
    
    ctx = get_base_context(request)
    ctx['form'] = form
    return render(request, 'create_community_post.html', ctx)

# ─────────────────────────────────────────────────────────
# Trust & Safety
# ─────────────────────────────────────────────────────────
@login_required
def endorse_user(request, user_id):
    from django.shortcuts import get_object_or_404
    from django.contrib import messages
    
    target_user = get_object_or_404(User, id=user_id)
    if request.method == "POST" and target_user != request.user:
        if not Endorsement.objects.filter(endorser=request.user, endorsed=target_user).exists():
            Endorsement.objects.create(endorser=request.user, endorsed=target_user)
            target_user.profile.trust_score += 1
            target_user.profile.save()
            Notification.objects.create(
                recipient=target_user,
                sender=request.user,
                notif_type='new_message', 
                message=f"{request.user.username} has endorsed you for being a trusted city-mate!"
            )
            messages.success(request, f"You successfully endorsed {target_user.username}!")
    return redirect('chat', user_id=target_user.id)