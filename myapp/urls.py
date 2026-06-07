from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index1'),
    path('upload/', views.upload_aadhaar, name='upload_aadhaar'),
    path('register/', views.register_details, name='register_details'),
    path('success/', views.success, name='success'),
    # path('login/', views.login_page, name='login'),
    path('verify_user/', views.verify_user, name='verify_user'),
    path('verify_otp/', views.verify_otp, name='verify_otp'),
    path('home/', views.user_home, name='home'),
    path('logout/', views.logout, name='logout'),
    path('save_prescription/', views.save_prescription, name='save_prescription'),
    path('prescription/<str:aadhaar_number>/', views.prescription_view, name='prescription_view'),




    path('send-request/', views.send_request, name='send_request'),
    path('handle-request/<int:connection_id>/', views.handle_request, name='handle_request'),

path('remove-connection/<str:aadhaar_number>/', views.remove_connection, name='remove_connection'),

 path('admin-login/', views.login_page, name='admin_login'),
    
]
