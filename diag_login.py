import os
import django
from django.conf import settings
from django.test import Client
from django.urls import reverse
# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from users.models import Voter

def run_diagnostic():
    client = Client()
    
    # Create a test user if it doesn't exist
    username = 'diag_user'
    password = 'Password123!'
    email = 'diag@example.com'
    
    user, created = Voter.objects.get_or_create(username=username, email=email)
    if created:
        user.set_password(password)
        user.save()
        print(f"Created user {username}")
    else:
        print(f"User {username} already exists")
    
    # Attempt login
    print(f"Attempting login for {username}...")
    login_url = reverse('login')
    response = client.post(login_url, {
        'username': username,
        'password': password
    })
    
    print(f"Login Response Status: {response.status_code}")
    if response.status_code == 302:
        print(f"Redirected to: {response.url}")
        # Check if redirected to OTP verification
        if 'verify-otp' in response.url:
            print("Successfully redirected to OTP verification page.")
            
            # Get the OTP from the updated user object
            user.refresh_from_db()
            otp = user.otp
            print(f"Generated OTP: {otp}")
            
            # Attempt OTP verification
            verify_url = reverse('verify_otp')
            response = client.post(verify_url, {'otp': otp})
            print(f"OTP Verification Status: {response.status_code}")
            if response.status_code == 302:
                print(f"Successfully logged in and redirected to: {response.url}")
            else:
                print("OTP Verification failed!")
                if hasattr(response, 'context') and response.context and 'form' in response.context:
                    print(f"Errors: {response.context['form'].errors}")
        else:
            print("Unexpected redirect URL.")
    else:
        print("Login failed!")
        if hasattr(response, 'context') and response.context and 'form' in response.context:
            print(f"Errors: {response.context['form'].errors}")

if __name__ == '__main__':
    try:
        run_diagnostic()
    except Exception as e:
        import traceback
        traceback.print_exc()
