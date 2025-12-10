from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator, MinValueValidator
from django.utils import timezone


class Test(models.Model):
    """
    Imtihon (Test) modeli
    """
    subject = models.CharField(
        max_length=200, 
        verbose_name="Fan nomi",
        help_text="Masalan: Matematika, Ingliz tili"
    )
    price = models.IntegerField(
        verbose_name="Narxi (so'm)",
        validators=[MinValueValidator(0)],
        help_text="Test narxi so'mda"
    )
    address = models.CharField(
        max_length=300, 
        verbose_name="Manzil",
        help_text="Imtihon o'tkaziladigan joy"
    )
    date = models.DateTimeField(
        verbose_name="Imtihon sanasi",
        help_text="Imtihon boshlanish vaqti"
    )
    duration = models.IntegerField(
        verbose_name="Davomiyligi (daqiqa)",
        default=120,
        validators=[MinValueValidator(1)],
        help_text="Test davomiyligi daqiqalarda"
    )
    max_students = models.IntegerField(
        verbose_name="Maksimal talabalar soni",
        default=30,
        validators=[MinValueValidator(1)],
        help_text="Testga qabul qilinadigan maksimal talabalar soni"
    )
    is_active = models.BooleanField(
        verbose_name="Faolmi?",
        default=True,
        help_text="Test ro'yxatga ochiqmi?"
    )
    description = models.TextField(
        verbose_name="Tavsif",
        blank=True,
        null=True,
        help_text="Test haqida qo'shimcha ma'lumot"
    )
    created_by = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        verbose_name="Yaratuvchi",
        related_name='created_tests'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Yaratilgan vaqt"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="O'zgartirilgan vaqt"
    )
    
    class Meta:
        ordering = ['date']
        verbose_name = "Test"
        verbose_name_plural = "Testlar"
        indexes = [
            models.Index(fields=['date', 'is_active']),
            models.Index(fields=['subject']),
        ]
    
    def __str__(self):
        return f"{self.subject} - {self.date.strftime('%d.%m.%Y %H:%M')}"
    
    @property
    def is_full(self):
        """Test to'ldimi?"""
        return self.registrations.count() >= self.max_students
    
    @property
    def is_past(self):
        """Test o'tib ketdimi?"""
        return self.date < timezone.now()
    
    @property
    def available_slots(self):
        """Qancha joy bor?"""
        return self.max_students - self.registrations.count()
    
    @property
    def registration_count(self):
        """Ro'yxatdan o'tganlar soni"""
        return self.registrations.count()


class TestRegistration(models.Model):
    """
    Testga ro'yxatdan o'tish modeli
    """
    
    # Telefon raqam validatori
    phone_regex = RegexValidator(
        regex=r'^\+998\d{9}$',
        message="Telefon raqam +998XXXXXXXXX formatida bo'lishi kerak"
    )
    
    # Status tanlovlari
    STATUS_CHOICES = [
        ('pending', 'Kutilmoqda'),
        ('confirmed', 'Tasdiqlangan'),
        ('cancelled', 'Bekor qilingan'),
        ('completed', 'Yakunlangan'),
    ]
    
    test = models.ForeignKey(
        Test, 
        on_delete=models.CASCADE, 
        related_name='registrations',
        verbose_name="Test"
    )
    full_name = models.CharField(
        max_length=200, 
        verbose_name="To'liq ismi",
        help_text="Familiya Ism Otasining ismi"
    )
    phone_number = models.CharField(
        max_length=13, 
        validators=[phone_regex],
        verbose_name="Telefon raqami",
        help_text="+998901234567 formatida"
    )
    email = models.EmailField(
        verbose_name="Email",
        blank=True,
        null=True,
        help_text="Elektron pochta (ixtiyoriy)"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name="Status"
    )
    payment_status = models.BooleanField(
        default=False,
        verbose_name="To'lov holati",
        help_text="To'lov qildimi?"
    )
    notes = models.TextField(
        verbose_name="Izohlar",
        blank=True,
        null=True,
        help_text="Qo'shimcha izohlar"
    )
    registered_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Ro'yxatdan o'tgan vaqt"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="O'zgartirilgan vaqt"
    )
    
    class Meta:
        ordering = ['-registered_at']
        verbose_name = "Ro'yxatdan o'tish"
        verbose_name_plural = "Ro'yxatdan o'tganlar"
        unique_together = ['test', 'phone_number']
        indexes = [
            models.Index(fields=['test', 'status']),
            models.Index(fields=['phone_number']),
        ]
    
    def __str__(self):
        return f"{self.full_name} - {self.test.subject}"
    
    def save(self, *args, **kwargs):
        # Telefon raqamni formatlash
        if self.phone_number:
            phone = self.phone_number.replace(' ', '').replace('-', '')
            if not phone.startswith('+998'):
                if phone.startswith('998'):
                    phone = '+' + phone
                elif phone.startswith('8'):
                    phone = '+998' + phone[1:]
                else:
                    phone = '+998' + phone
            self.phone_number = phone
        super().save(*args, **kwargs)