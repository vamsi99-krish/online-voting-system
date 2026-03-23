from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.core.mail import send_mail
from django.utils import timezone
from django.contrib import messages
import random
import base64

from .forms import VoterCreationForm, OTPVerifyForm
from .models import Voter
from .face_utils import detect_face, save_face_photo

def register(request):
    if request.method == 'POST':
        form = VoterCreationForm(request.POST)
        face_photo_data = request.POST.get('face_photo_data', '')
        
        if form.is_valid():
            # Validate face photo
            if not face_photo_data:
                messages.error(request, 'Please capture your face photo before registering.')
                return render(request, 'users/register.html', {'form': form})
            
            # Decode and validate face
            try:
                if ',' in face_photo_data:
                    raw_data = face_photo_data.split(',')[1]
                else:
                    raw_data = face_photo_data
                image_bytes = base64.b64decode(raw_data)
                
                if not detect_face(image_bytes):
                    messages.error(request, 'No face detected in the captured photo. Please retake with your face clearly visible.')
                    return render(request, 'users/register.html', {'form': form})
            except Exception as e:
                messages.error(request, 'Invalid face photo. Please try capturing again.')
                return render(request, 'users/register.html', {'form': form})
            
            user = form.save(commit=False)
            user.save()
            
            # Save face photo
            face_file = save_face_photo(face_photo_data)
            user.face_photo.save(f'face_{user.username}.jpg', face_file, save=True)
            
            # Generate OTP
            otp = str(random.randint(100000, 999999))
            user.otp = otp
            user.otp_created_at = timezone.now()
            user.save()
            
            print(f"SMS Simulation: Sending OTP {otp} to {user.phone_number if user.phone_number else 'unknown'}")
            
            send_mail(
                'Your Registration OTP',
                f'Your OTP for Democra voting system is: {otp}\nIt is valid for 10 minutes.',
                'noreply@democra.local',
                [user.email],
                fail_silently=False,
            )
            
            request.session['pre_2fa_user_id'] = user.id
            return redirect('verify_otp')
    else:
        form = VoterCreationForm()
    return render(request, 'users/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            otp = str(random.randint(100000, 999999))
            user.otp = otp
            user.otp_created_at = timezone.now()
            user.save()
            
            print(f"SMS Simulation: Sending OTP {otp} to {user.phone_number if user.phone_number else 'unknown'}")

            send_mail(
                'Your Login OTP',
                f'Your OTP for Democra voting system is: {otp}\nIt is valid for 10 minutes.',
                'noreply@democra.local',
                [user.email],
                fail_silently=False,
            )
            
            request.session['pre_2fa_user_id'] = user.id
            return redirect('verify_otp')
    else:
        form = AuthenticationForm()
    return render(request, 'users/login.html', {'form': form})

def verify_otp_view(request):
    if 'pre_2fa_user_id' not in request.session:
        messages.error(request, 'Please initiate login or registration first.')
        return redirect('login')
        
    user_id = request.session['pre_2fa_user_id']
    try:
        user = Voter.objects.get(id=user_id)
    except Voter.DoesNotExist:
        return redirect('login')

    if request.method == 'POST':
        form = OTPVerifyForm(request.POST)
        if form.is_valid():
            entered_otp = form.cleaned_data.get('otp')
            if user.otp == entered_otp:
                time_diff = timezone.now() - user.otp_created_at
                if time_diff.total_seconds() <= 600:
                    login(request, user)
                    del request.session['pre_2fa_user_id']
                    user.otp = ''
                    user.save()
                    return redirect('index')
                else:
                    messages.error(request, 'OTP has expired. Please attempt to login again.')
                    return redirect('login')
            else:
                messages.error(request, 'Invalid OTP. Please try again.')
    else:
        form = OTPVerifyForm()
        
    from django.conf import settings
    return render(request, 'users/verify_otp.html', {
        'form': form,
        'email': user.email,
        'debug_otp': user.otp if settings.DEBUG else None,
    })
