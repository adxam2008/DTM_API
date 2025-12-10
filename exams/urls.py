from django.urls import path
from .views import (
    TestListAPIView,
    TestDetailAPIView,
    TestRegistrationAPIView,
    UpcomingTestsAPIView,
    PopularTestsAPIView,
    TestStatisticsAPIView,
    MyRegistrationsAPIView,
)

app_name = 'exams'

urlpatterns = [
    # Testlar
    path('tests/', TestListAPIView.as_view(), name='test-list'),
    path('tests/<int:id>/', TestDetailAPIView.as_view(), name='test-detail'),
    path('tests/upcoming/', UpcomingTestsAPIView.as_view(), name='test-upcoming'),
    path('tests/popular/', PopularTestsAPIView.as_view(), name='test-popular'),
    
    # Ro'yxatdan o'tish
    path('tests/register/', TestRegistrationAPIView.as_view(), name='test-register'),
    path('tests/my-registrations/', MyRegistrationsAPIView.as_view(), name='my-registrations'),
    
    # Statistika
    path('tests/statistics/', TestStatisticsAPIView.as_view(), name='test-statistics'),
]