from rest_framework import serializers
from django.utils import timezone
from .models import Test, TestRegistration


class TestSerializer(serializers.ModelSerializer):
    """
    Test modeli uchun serializer
    """
    created_by_name = serializers.CharField(
        source='created_by.get_full_name', 
        read_only=True
    )
    is_full = serializers.BooleanField(read_only=True)
    is_past = serializers.BooleanField(read_only=True)
    available_slots = serializers.IntegerField(read_only=True)
    registration_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Test
        fields = [
            'id',
            'subject',
            'price',
            'address',
            'date',
            'duration',
            'max_students',
            'is_active',
            'description',
            'created_by_name',
            'is_full',
            'is_past',
            'available_slots',
            'registration_count',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['created_by', 'created_at', 'updated_at']


class TestListSerializer(serializers.ModelSerializer):
    """
    Testlar ro'yxati uchun qisqartirilgan serializer
    """
    available_slots = serializers.IntegerField(read_only=True)
    is_full = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Test
        fields = [
            'id',
            'subject',
            'price',
            'address',
            'date',
            'duration',
            'is_active',
            'available_slots',
            'is_full'
        ]


class TestRegistrationSerializer(serializers.ModelSerializer):
    """
    Test ro'yxatdan o'tish uchun serializer
    """
    selected_test_id = serializers.IntegerField(write_only=True)
    test_details = TestListSerializer(source='test', read_only=True)
    
    class Meta:
        model = TestRegistration
        fields = [
            'id',
            'full_name',
            'phone_number',
            'email',
            'selected_test_id',
            'test_details',
            'status',
            'payment_status',
            'notes',
            'registered_at',
            'updated_at'
        ]
        read_only_fields = ['status', 'payment_status', 'registered_at', 'updated_at']
    
    def validate_selected_test_id(self, value):
        """Test ID validatsiyasi"""
        try:
            test = Test.objects.get(id=value)
        except Test.DoesNotExist:
            raise serializers.ValidationError(
                "Bunday ID bilan test topilmadi."
            )
        
        # Test faol emasligini tekshirish
        if not test.is_active:
            raise serializers.ValidationError(
                "Bu test hozirda faol emas."
            )
        
        # Test o'tib ketganligini tekshirish
        if test.is_past:
            raise serializers.ValidationError(
                "Bu test allaqachon o'tib ketgan."
            )
        
        # Test to'ldirilganligini tekshirish
        if test.is_full:
            raise serializers.ValidationError(
                f"Bu testga ro'yxat to'liq. Maksimal {test.max_students} kishi."
            )
        
        return value
    
    def validate_full_name(self, value):
        """Ism validatsiyasi"""
        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                "To'liq ism kamida 3 ta belgidan iborat bo'lishi kerak."
            )
        
        # Faqat harflar va bo'sh joy
        if not all(c.isalpha() or c.isspace() or c in "'-" for c in value):
            raise serializers.ValidationError(
                "To'liq ismda faqat harflar bo'lishi kerak."
            )
        
        return value.strip().title()
    
    def validate_phone_number(self, value):
        """Telefon raqam validatsiyasi"""
        # Bo'sh joylarni olib tashlash
        phone = value.replace(' ', '').replace('-', '')
        
        # +998 prefiksini avtomatik qo'shish
        if not phone.startswith('+998'):
            if phone.startswith('998'):
                phone = '+' + phone
            elif phone.startswith('8'):
                phone = '+998' + phone[1:]
            else:
                phone = '+998' + phone
        
        # Uzunlikni tekshirish
        if len(phone) != 13:
            raise serializers.ValidationError(
                "Telefon raqam +998XXXXXXXXX formatida bo'lishi kerak (13 ta belgi)."
            )
        
        # Faqat raqamlar (+998 dan keyin)
        if not phone[4:].isdigit():
            raise serializers.ValidationError(
                "Telefon raqamda faqat raqamlar bo'lishi kerak."
            )
        
        return phone
    
    def validate_email(self, value):
        """Email validatsiyasi"""
        if value:
            value = value.lower().strip()
        return value
    
    def validate(self, data):
        """Umumiy validatsiya"""
        test_id = data.get('selected_test_id')
        phone = data.get('phone_number')
        
        # Bir xil telefon raqam bilan bir xil testga ikki marta ro'yxatdan o'tishni oldini olish
        if test_id and phone:
            existing = TestRegistration.objects.filter(
                test_id=test_id,
                phone_number=phone
            ).exclude(status='cancelled').first()
            
            if existing:
                raise serializers.ValidationError({
                    'phone_number': "Siz allaqachon bu testga ro'yxatdan o'tgansiz."
                })
        
        return data
    
    def create(self, validated_data):
        """Ro'yxatdan o'tishni yaratish"""
        test_id = validated_data.pop('selected_test_id')
        test = Test.objects.get(id=test_id)
        
        registration = TestRegistration.objects.create(
            test=test,
            **validated_data
        )
        
        return registration


class TestRegistrationListSerializer(serializers.ModelSerializer):
    """
    Admin uchun ro'yxatdan o'tganlar ro'yxati
    """
    test_name = serializers.CharField(source='test.subject', read_only=True)
    test_date = serializers.DateTimeField(source='test.date', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = TestRegistration
        fields = [
            'id',
            'full_name',
            'phone_number',
            'email',
            'test_name',
            'test_date',
            'status',
            'status_display',
            'payment_status',
            'registered_at'
        ]


class TestStatisticsSerializer(serializers.Serializer):
    """
    Test statistikasi uchun serializer
    """
    total_tests = serializers.IntegerField()
    active_tests = serializers.IntegerField()
    total_registrations = serializers.IntegerField()
    pending_registrations = serializers.IntegerField()
    confirmed_registrations = serializers.IntegerField()
    cancelled_registrations = serializers.IntegerField()