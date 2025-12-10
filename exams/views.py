from rest_framework import generics, status, filters
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from django.utils import timezone
from django.db.models import Count, Q
from .models import Test, TestRegistration
from .serializers import (
    TestSerializer, 
    TestListSerializer,
    TestRegistrationSerializer,
    TestRegistrationListSerializer,
    TestStatisticsSerializer
)


class TestListAPIView(generics.ListAPIView):
    """
    Barcha testlar ro'yxati
    GET /api/tests/
    
    Filters:
    - subject: Fan nomi bo'yicha
    - is_active: Faol testlar
    - date_from: Sanadan boshlab
    - date_to: Sanagacha
    
    Search: subject, address, description
    Ordering: date, price, created_at
    """
    queryset = Test.objects.filter(is_active=True, date__gte=timezone.now())
    serializer_class = TestListSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['subject', 'is_active']
    search_fields = ['subject', 'address', 'description']
    ordering_fields = ['date', 'price', 'created_at']
    ordering = ['date']
    
    @swagger_auto_schema(
        operation_description="Barcha testlarni olish (pagination, filter, search bilan)",
        manual_parameters=[
            openapi.Parameter('subject', openapi.IN_QUERY, description="Fan nomi", type=openapi.TYPE_STRING),
            openapi.Parameter('search', openapi.IN_QUERY, description="Qidiruv so'zi", type=openapi.TYPE_STRING),
            openapi.Parameter('ordering', openapi.IN_QUERY, description="Tartiblash (date, -date, price, -price)", type=openapi.TYPE_STRING),
            openapi.Parameter('page', openapi.IN_QUERY, description="Sahifa raqami", type=openapi.TYPE_INTEGER),
        ],
        responses={200: TestListSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class TestDetailAPIView(generics.RetrieveAPIView):
    """
    Bitta testning to'liq ma'lumoti
    GET /api/tests/<id>/
    """
    queryset = Test.objects.filter(is_active=True)
    serializer_class = TestSerializer
    lookup_field = 'id'
    
    @swagger_auto_schema(
        operation_description="Test ma'lumotlarini olish",
        responses={
            200: TestSerializer(),
            404: "Test topilmadi"
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class TestRegistrationAPIView(generics.CreateAPIView):
    """
    Testga ro'yxatdan o'tish
    POST /api/tests/register/
    """
    queryset = TestRegistration.objects.all()
    serializer_class = TestRegistrationSerializer
    
    @swagger_auto_schema(
        operation_description="Testga ro'yxatdan o'tish",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['full_name', 'phone_number', 'selected_test_id'],
            properties={
                'full_name': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='To\'liq ismi (Familiya Ism Otasining ismi)',
                    example='Aliyev Ali Valiyevich'
                ),
                'phone_number': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Telefon raqam (+998901234567 yoki 901234567)',
                    example='901234567'
                ),
                'email': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Email (ixtiyoriy)',
                    example='ali@example.com'
                ),
                'selected_test_id': openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description='Test ID raqami',
                    example=1
                ),
                'notes': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='Qo\'shimcha izohlar (ixtiyoriy)',
                    example='Ertalab 09:00 da kela olmayman'
                ),
            }
        ),
        responses={
            201: openapi.Response(
                description="Muvaffaqiyatli ro'yxatdan o'tdi",
                examples={
                    "application/json": {
                        "success": True,
                        "message": "Ro'yxatdan o'tish muvaffaqiyatli!",
                        "data": {
                            "id": 1,
                            "full_name": "Aliyev Ali Valiyevich",
                            "phone_number": "+998901234567"
                        }
                    }
                }
            ),
            400: openapi.Response(
                description="Noto'g'ri ma'lumotlar",
                examples={
                    "application/json": {
                        "success": False,
                        "message": "Ma'lumotlar noto'g'ri",
                        "errors": {
                            "phone_number": ["Siz allaqachon bu testga ro'yxatdan o'tgansiz."]
                        }
                    }
                }
            )
        }
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        
        if serializer.is_valid():
            self.perform_create(serializer)
            return Response(
                {
                    'success': True,
                    'message': "Ro'yxatdan o'tish muvaffaqiyatli bajarildi!",
                    'data': serializer.data
                },
                status=status.HTTP_201_CREATED
            )
        
        return Response(
            {
                'success': False,
                'message': "Ma'lumotlar noto'g'ri kiritilgan",
                'errors': serializer.errors
            },
            status=status.HTTP_400_BAD_REQUEST
        )


class UpcomingTestsAPIView(generics.ListAPIView):
    """
    Yaqinlashib kelayotgan testlar (keyingi 7 kun)
    GET /api/tests/upcoming/
    """
    serializer_class = TestListSerializer
    
    def get_queryset(self):
        now = timezone.now()
        week_later = now + timezone.timedelta(days=7)
        return Test.objects.filter(
            is_active=True,
            date__gte=now,
            date__lte=week_later
        ).order_by('date')
    
    @swagger_auto_schema(
        operation_description="Keyingi 7 kun ichidagi testlar",
        responses={200: TestListSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class PopularTestsAPIView(generics.ListAPIView):
    """
    Mashhur testlar (ko'p ro'yxatdan o'tganlar)
    GET /api/tests/popular/
    """
    serializer_class = TestListSerializer
    
    def get_queryset(self):
        return Test.objects.filter(
            is_active=True,
            date__gte=timezone.now()
        ).annotate(
            reg_count=Count('registrations')
        ).order_by('-reg_count')[:10]
    
    @swagger_auto_schema(
        operation_description="Eng mashhur 10 ta test",
        responses={200: TestListSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class TestStatisticsAPIView(APIView):
    """
    Test statistikasi
    GET /api/tests/statistics/
    """
    
    @swagger_auto_schema(
        operation_description="Umumiy test statistikasi",
        responses={200: TestStatisticsSerializer()}
    )
    def get(self, request):
        total_tests = Test.objects.count()
        active_tests = Test.objects.filter(is_active=True).count()
        total_registrations = TestRegistration.objects.count()
        
        stats = {
            'total_tests': total_tests,
            'active_tests': active_tests,
            'total_registrations': total_registrations,
            'pending_registrations': TestRegistration.objects.filter(status='pending').count(),
            'confirmed_registrations': TestRegistration.objects.filter(status='confirmed').count(),
            'cancelled_registrations': TestRegistration.objects.filter(status='cancelled').count(),
        }
        
        serializer = TestStatisticsSerializer(stats)
        return Response(serializer.data)


class MyRegistrationsAPIView(generics.ListAPIView):
    """
    Telefon raqam bo'yicha ro'yxatdan o'tishlar
    GET /api/tests/my-registrations/?phone=+998901234567
    """
    serializer_class = TestRegistrationListSerializer
    
    def get_queryset(self):
        phone = self.request.query_params.get('phone', None)
        if phone:
            # Telefon raqamni formatlash
            phone = phone.replace(' ', '').replace('-', '')
            if not phone.startswith('+998'):
                if phone.startswith('998'):
                    phone = '+' + phone
                else:
                    phone = '+998' + phone
            
            return TestRegistration.objects.filter(
                phone_number=phone
            ).order_by('-registered_at')
        return TestRegistration.objects.none()
    
    @swagger_auto_schema(
        operation_description="Telefon raqam bo'yicha ro'yxatdan o'tishlarni ko'rish",
        manual_parameters=[
            openapi.Parameter(
                'phone', 
                openapi.IN_QUERY, 
                description="Telefon raqam (+998901234567 yoki 901234567)", 
                type=openapi.TYPE_STRING,
                required=True
            ),
        ],
        responses={200: TestRegistrationListSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        phone = request.query_params.get('phone', None)
        if not phone:
            return Response(
                {
                    'success': False,
                    'message': "Telefon raqam kiritilmagan",
                    'data': []
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().get(request, *args, **kwargs)