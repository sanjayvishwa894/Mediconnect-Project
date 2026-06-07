from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import AadhaarUser
import pytesseract
from PIL import Image
import re


def index(request):
    return render(request, 'index1.html')
    
from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import AadhaarUser
import pytesseract
from PIL import Image
import re

import os
from django.conf import settings
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import AadhaarUser
import pytesseract
from PIL import Image
import re


# Function to extract Aadhaar details from image (without saving it)
def extract_aadhaar_details(image):
    text = pytesseract.image_to_string(Image.open(image))

    # Extract Aadhaar number (12-digit format with spaces)
    aadhaar_match = re.search(r'\b\d{4}\s\d{4}\s\d{4}\b', text)

    # Extract Enrollment number (14-digit format with slashes)
    enrollment_match = re.search(r'\b\d{4}/\d{5}/\d{5}\b', text)

    # Extract Mobile number (10-digit format)
    mobile_match = re.search(r'\b\d{10}\b', text)

    # Extract Date of Birth (Format: dd/mm/yyyy or dd-mm-yyyy)
    dob_match = re.search(r'\b(\d{2})[-/](\d{2})[-/](\d{4})\b', text)

    # Format the DOB if it exists
    dob = None
    if dob_match:
        day, month, year = dob_match.groups()
        dob = f"{year}-{month}-{day}"  # Format as yyyy-mm-dd

    return {
        'aadhaar_number': aadhaar_match.group() if aadhaar_match else '',
        'enrollment_number': enrollment_match.group() if enrollment_match else '',
        'mobile_number': mobile_match.group() if mobile_match else '',
        'dob': dob
    }



def upload_aadhaar(request):
    if request.method == 'POST' and request.FILES.get('aadhaar_image'):
        image = request.FILES['aadhaar_image']

        # Extract details (but do NOT save the image yet)
        extracted_data = extract_aadhaar_details(image)

        # If any of the required details are missing, show an error
        if not extracted_data['aadhaar_number'] or not extracted_data['enrollment_number'] or not extracted_data['mobile_number']:
            return render(request, 'upload.html', {'error': 'Upload the correct image'})

        # Check if Aadhaar number is already in the database
        if AadhaarUser.objects.filter(aadhaar_number=extracted_data['aadhaar_number']).exists():
            return render(request, 'upload.html', {'error': 'Aadhaar already exists'})

        # Temporarily store Aadhaar details in session (Image is NOT saved yet)
        request.session['aadhaar_data'] = extracted_data
        request.session['aadhaar_temp_image'] = image.name  # Store temp image name

        return redirect('register_details')

    return render(request, 'upload.html')


def register_details(request):
    aadhaar_data = request.session.get('aadhaar_data', {})

    if request.method == 'POST' and 'profile_image' in request.FILES and 'aadhaar_image' in request.FILES:
        name = request.POST.get('name')
        email = request.POST.get('email')
        email2 = request.POST.get('email2')  # Get the alternative email
        marital_status = request.POST.get('marital_status')
        address = request.POST.get('address')
        profile_image = request.FILES['profile_image']  # Get uploaded profile image
        aadhaar_image = request.FILES['aadhaar_image']  # Get uploaded Aadhaar image

        # Ensure extracted Aadhaar details exist
        aadhaar_number = aadhaar_data.get('aadhaar_number')
        enrollment_number = aadhaar_data.get('enrollment_number')
        mobile_number = aadhaar_data.get('mobile_number')
        dob = aadhaar_data.get('dob')  # Extracted DOB

        if not (name and email and email2 and marital_status and address and profile_image and aadhaar_image):
            return render(request, 'register.html', {'error': 'All fields are required', 'aadhaar_data': aadhaar_data})

        if AadhaarUser.objects.filter(aadhaar_number=aadhaar_number).exists():
            return render(request, 'register.html', {'error': 'Aadhaar already exists', 'aadhaar_data': aadhaar_data})

        # Save user details in the database, including Aadhaar image and DOB
        AadhaarUser.objects.create(
            aadhaar_number=aadhaar_number,
            enrollment_number=enrollment_number,
            mobile_number=mobile_number,
            name=name,
            email=email,
            email2=email2,  # Save alternative email
            marital_status=marital_status,
            address=address,
            profile_image=profile_image,  # Store profile image
            aadhaar_image=aadhaar_image,  # Store Aadhaar image
            dob=dob  # Store Date of Birth
        )

        return redirect('success')

    return render(request, 'register.html', {'aadhaar_data': aadhaar_data})






def success(request):
    return HttpResponse("<h2>Registration Successful!</h2>")




# views.py
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.core.mail import send_mail
from django.conf import settings
from .models import AadhaarUser
import random

def verify_user(request):
    if request.method == 'POST':
        aadhaar_number = request.POST.get('aadhaar_number')
        dob = request.POST.get('dob')

        # Check if the Aadhaar number exists
        user = AadhaarUser.objects.filter(aadhaar_number=aadhaar_number).first()
        if not user:
            return JsonResponse({'error': 'Aadhaar number not found'}, status=400)

        # Check if DOB matches
        if str(user.dob) != dob:
            return JsonResponse({'error': 'Invalid Date of Birth'}, status=400)

        # OTP Generation
        otp = random.randint(100000, 999999)
        request.session['otp'] = otp
        request.session['aadhaar_number'] = aadhaar_number

        # Send OTP email
        recipient_list = [user.email]
        if user.email2:
            recipient_list.append(user.email2)

        try:
            send_mail(
                subject='Your OTP for Verification',
                message=f'Your OTP is {otp}. It is valid for 10 minutes.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=recipient_list,
                fail_silently=False,
            )
            return JsonResponse({'message': 'OTP sent'})
        except Exception as e:
            return JsonResponse({'error': f'Error sending OTP: {str(e)}'}, status=500)

    return JsonResponse({'error': 'Invalid request method'}, status=405)



# Function to handle OTP verification
def verify_otp(request):
    if request.method == 'POST':
        entered_otp = request.POST.get('otp')
        session_otp = request.session.get('otp')

        if not session_otp:
            return JsonResponse({'error': 'Session expired. Please request a new OTP.'}, status=400)

        if str(entered_otp) == str(session_otp):
            del request.session['otp']

            aadhaar_number = request.session.get('aadhaar_number')
            user = AadhaarUser.objects.get(aadhaar_number=aadhaar_number)

            # Store user authentication in session
            request.session['user_authenticated'] = True
            return JsonResponse({'redirect_url': '/home/'})  # Redirect after successful verification

        return JsonResponse({'error': 'Invalid OTP'}, status=400)

    return JsonResponse({'error': 'Invalid request method'}, status=405)



# Function to render user home page
from django.shortcuts import render, redirect
from django.http import JsonResponse
from .models import AadhaarUser, Prescription

from django.db.models import Q
from django.contrib import messages
from .models import AadhaarUser, Prescription, FamilyConnection

def user_home(request):
    aadhaar_number = request.session.get('aadhaar_number')
    if not aadhaar_number:
        return redirect('login')

    try:
        user_details = AadhaarUser.objects.get(aadhaar_number=aadhaar_number)
        prescriptions = Prescription.objects.filter(aadhaar_number=aadhaar_number)

        # Distinct values for sorting/filtering
        doctor_names = prescriptions.values_list('doctor_name', flat=True).distinct()
        doctor_numbers = prescriptions.values_list('doctor_number', flat=True).distinct()
        hospital_names = prescriptions.values_list('hospital_name', flat=True).distinct()
        hospital_addresses = prescriptions.values_list('hospital_address', flat=True).distinct()
        
        # FamilyConnection logic
        pending_requests = FamilyConnection.objects.filter(
            receiver=user_details, status='pending'
        )

        accepted_connections = FamilyConnection.objects.filter(
            Q(sender=user_details) | Q(receiver=user_details),
            status='accepted'
        )
        context = {
    'pending_requests': pending_requests,
    # other context variables
}
        connected_members = []
        for conn in accepted_connections:
            if conn.sender == user_details:
                connected_members.append(conn.receiver)
            else:
                connected_members.append(conn.sender)

        # Prescriptions from connected family members
        family_prescriptions = Prescription.objects.filter(
            aadhaar_number__in=[user.aadhaar_number for user in connected_members]
        ).order_by('-date_of_prescription')  # Sorting family member prescriptions by date

        # Grouping family prescriptions by aadhaar_number for easy access in the template
        family_prescriptions_by_aadhaar = {}
        for prescription in family_prescriptions:
            if prescription.aadhaar_number not in family_prescriptions_by_aadhaar:
                family_prescriptions_by_aadhaar[prescription.aadhaar_number] = []
            family_prescriptions_by_aadhaar[prescription.aadhaar_number].append(prescription)

        return render(request, 'home.html', {
            'user_details': user_details,
            'prescriptions': prescriptions,
            'doctor_names': doctor_names,
            'doctor_numbers': doctor_numbers,
            'hospital_names': hospital_names,
            'hospital_addresses': hospital_addresses,
            'pending_requests': pending_requests,
            'connected_members': connected_members,
            'family_prescriptions_by_aadhaar': family_prescriptions_by_aadhaar,
        })

    except AadhaarUser.DoesNotExist:
        return JsonResponse({'error': 'User not found'}, status=404)




from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from .models import AadhaarUser, FamilyConnection

def send_request(request):
    if request.method == "POST":
        receiver_aadhaar = request.POST.get("aadhaar_number")
        sender_aadhaar = request.session.get("aadhaar_number")

        if not sender_aadhaar:
            messages.error(request, "You must be logged in.")
            return redirect("login")

        try:
            sender = AadhaarUser.objects.get(aadhaar_number=sender_aadhaar)
            receiver = AadhaarUser.objects.get(aadhaar_number=receiver_aadhaar)

            if sender == receiver:
                messages.error(request, "You can't send a request to yourself.")

            else:
                # Check if any existing connection exists between sender and receiver
                existing_connection = FamilyConnection.objects.filter(
                    (Q(sender=sender, receiver=receiver) | Q(sender=receiver, receiver=sender))
                ).first()

                if existing_connection:
                    if existing_connection.status == "accepted":
                        messages.info(request, "You are already connected.")
                    elif existing_connection.status == "pending":
                        messages.info(request, "A request is already pending.")
                    elif existing_connection.status == "rejected":
                        # Allow resending by creating a new pending connection or resetting the status
                        existing_connection.sender = sender
                        existing_connection.receiver = receiver
                        existing_connection.status = "pending"
                        existing_connection.save()
                        messages.success(request, f"Request re-sent to {receiver.name}.")
                else:
                    FamilyConnection.objects.create(sender=sender, receiver=receiver)
                    messages.success(request, f"Request sent to {receiver.name}.")

        except AadhaarUser.DoesNotExist:
            messages.error(request, "User with this Aadhaar number not found.")

    return redirect("home")




def handle_request(request, connection_id):
    if request.method == "POST":
        action = request.POST.get('action')
        try:
            connection = get_object_or_404(FamilyConnection, id=connection_id)
            user_aadhaar = request.session.get('aadhaar_number')

            if connection.receiver.aadhaar_number != user_aadhaar:
                messages.error(request, "Unauthorized action.")
                return redirect("home")

            if action == "accept":
                connection.status = "accepted"
                connection.save()
                messages.success(request, "Request accepted.")
            elif action == "reject":
                connection.status = "rejected"
                connection.save()
                messages.info(request, "Request rejected.")
            else:
                messages.error(request, "Invalid action.")

        except Exception as e:
            messages.error(request, f"Error: {e}")

    return redirect("home")







# Logout function
def logout(request):
    request.session.flush()
    return redirect('login')




# Function to handle login page rendering
# def login_page(request):
#     return render(request, 'login.html')
from django.shortcuts import render
from .models import ALogin

def login_page(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if ALogin.objects.filter(username=username, password=password).exists():
            request.session['admin_logged_in'] = True
            return render(request, 'upload.html')  # or redirect to a URL name
        else:
            return render(request, 'login.html', {'error_message': 'Invalid username or password.'})

    return render(request, 'login.html')






# views.py

from django.shortcuts import render, redirect
from django.contrib import messages
from .models import AadhaarUser, Prescription
from datetime import date

# Function to calculate age from date of birth
def calculate_age(dob):
    today = date.today()
    age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    return age

from django.shortcuts import render, redirect
from django.contrib import messages
import datetime



from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Prescription, AadhaarUser
import datetime

def save_prescription(request):
    if request.method == 'POST':
        try:
            aadhaar_number = request.POST.get('aadhaar_number')
            doctor_name = request.POST.get('doctor_name')
            doctor_number = request.POST.get('doctor_number')
            hospital_name = request.POST.get('hospital_name')
            hospital_address = request.POST.get('hospital_address')
            issue = request.POST.get('issue')
            date_of_prescription = request.POST.get('date_of_prescription')
            captured_image = request.FILES.get('captured_image')

            # Fetch AadhaarUser instance based on aadhaar_number
            aadhaar_user = AadhaarUser.objects.get(aadhaar_number=aadhaar_number)
            age = calculate_age(aadhaar_user.dob)

            # Create and save Prescription instance
            prescription = Prescription(
                aadhaar_number=aadhaar_user.aadhaar_number,
                doctor_name=doctor_name,
                doctor_number=doctor_number,  # Store the doctor number
                hospital_name=hospital_name,
                hospital_address=hospital_address,
                issue=issue,
                date_of_prescription=date_of_prescription,
                age=age,
                captured_image=captured_image
            )
            prescription.save()

            messages.success(request, 'Prescription saved successfully!')
            return redirect('home')  # Redirect to home after saving

        except AadhaarUser.DoesNotExist:
            messages.error(request, 'Aadhaar number not found.')
        except Exception as e:
            messages.error(request, f"Error: {str(e)}")

    # Fetch dynamic options for the form based on the Aadhaar number
    aadhaar_number = request.session.get('aadhaar_number')

    if not aadhaar_number:
        return redirect('login')  # Redirect to login if Aadhaar number is not in session

    # Pass data to the template if needed
    context = {
        'aadhaar_number': aadhaar_number,  # Pass Aadhaar number if needed for the form
    }

    return render(request, 'home.html', context)










from django.shortcuts import render
from .models import AadhaarUser, Prescription
from django.utils import timezone

def prescription_view(request, aadhaar_number):
    try:
        # Fetch the user based on Aadhaar number
        aadhaar_user = AadhaarUser.objects.get(aadhaar_number=aadhaar_number)

        # Fetch all prescriptions related to the user
        prescriptions = Prescription.objects.filter(aadhaar_user=aadhaar_user)

        # Sorting functionality
        sort_by = request.GET.get('sort_by', 'date_of_prescription')  # Default to sorting by date
        if sort_by == 'doctor_name':
            prescriptions = prescriptions.order_by('doctor_name')
        elif sort_by == 'hospital_name':
            prescriptions = prescriptions.order_by('hospital_name')
        elif sort_by == 'month':
            # Filter prescriptions by the current month
            current_date = timezone.now()
            prescriptions = prescriptions.filter(date_of_prescription__month=current_date.month)
        
        # Return the rendered template with user details and prescriptions
        return render(request, 'home.html', {'aadhaar_user': aadhaar_user, 'prescriptions': prescriptions, 'sort_by': sort_by})
    
    except AadhaarUser.DoesNotExist:
        # Handle the case where Aadhaar number is not found
        return render(request, 'home.html', {'error': 'User not found'})


from django.views.decorators.http import require_POST



from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from .models import FamilyConnection, AadhaarUser
from django.db.models import Q

def remove_connection(request, aadhaar_number):
    current_user_aadhaar = request.session.get('aadhaar_number')

    if not current_user_aadhaar:
        messages.error(request, "Session expired. Please log in again.")
        return redirect("login")

    try:
        user1 = get_object_or_404(AadhaarUser, aadhaar_number=current_user_aadhaar)
        user2 = get_object_or_404(AadhaarUser, aadhaar_number=aadhaar_number)

        connection = FamilyConnection.objects.filter(
            Q(sender=user1, receiver=user2) | Q(sender=user2, receiver=user1),
            status='accepted'
        ).first()

        if connection:
            connection.delete()
            messages.success(request, "Connection removed successfully.")
        else:
            messages.error(request, "Connection not found.")

    except Exception as e:
        messages.error(request, f"Error: {str(e)}")

    return redirect("home")








