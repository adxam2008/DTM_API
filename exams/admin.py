from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count
from .models import Test, TestRegistration


@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'subject',
        'colored_price',
        'address',
        'formatted_date',
        'duration',
        'registration_info',
        'colored_status',
        'created_by'
    ]
    list_filter = [
        'is_active',
        'subject',
        'date',
        'created_by',
        'created_at'
    ]
    search_fields = [
        'subject',
        'address',
        'description'
    ]
    readonly_fields = [
        'created_by',
        'created_at',
        'updated_at',
        'registration_count_display'
    ]
    fieldsets = (
        ('Asosiy malumotlar', {
            'fields': ('subject', 'description', 'price')
        }),
        ('Vaqt va joy', {
            'fields': ('date', 'duration', 'address')
        }),
        ('Sozlamalar', {
            'fields': ('max_students', 'is_active')
        }),
        ('Qoshimcha', {
            'fields': ('created_by', 'created_at', 'updated_at', 'registration_count_display'),
            'classes': ('collapse',)
        }),
    )
    date_hierarchy = 'date'
    ordering = ['date']
    list_per_page = 20
    
    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
    
    def colored_price(self, obj):
        if obj.price >= 100000:
            color = 'red'
        elif obj.price >= 50000:
            color = 'orange'
        else:
            color = 'green'
        price_formatted = str(obj.price)
        return format_html(
            '<span style="color: {}; font-weight: bold;">{} som</span>',
            color,
            price_formatted
        )
    colored_price.short_description = 'Narxi'
    
    def formatted_date(self, obj):
        return obj.date.strftime('%d.%m.%Y %H:%M')
    formatted_date.short_description = 'Sana'
    formatted_date.admin_order_field = 'date'
    
    def registration_info(self, obj):
        count = obj.registration_count
        max_students = obj.max_students
        percentage = (count / max_students * 100) if max_students > 0 else 0
        
        if percentage >= 90:
            color = 'red'
        elif percentage >= 70:
            color = 'orange'
        else:
            color = 'green'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}/{} ({}%)</span>',
            color,
            count,
            max_students,
            int(percentage)
        )
    registration_info.short_description = 'Royxat'
    
    def colored_status(self, obj):
        if not obj.is_active:
            return format_html('<span style="color: gray;">Faol emas</span>')
        elif obj.is_past:
            return format_html('<span style="color: blue;">Otdi</span>')
        elif obj.is_full:
            return format_html('<span style="color: red;">Toliq</span>')
        else:
            return format_html('<span style="color: green;">Ochiq</span>')
    colored_status.short_description = 'Status'
    
    def registration_count_display(self, obj):
        return "{} ta talaba".format(obj.registration_count)
    registration_count_display.short_description = 'Royxatdan otganlar'
    
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.select_related('created_by').annotate(
            reg_count=Count('registrations')
        )


@admin.register(TestRegistration)
class TestRegistrationAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'full_name',
        'phone_number',
        'test_info',
        'colored_status',
        'colored_payment',
        'registered_at'
    ]
    list_filter = [
        'status',
        'payment_status',
        'test',
        'registered_at'
    ]
    search_fields = [
        'full_name',
        'phone_number',
        'email',
        'test__subject'
    ]
    readonly_fields = [
        'registered_at',
        'updated_at'
    ]
    fieldsets = (
        ('Talaba malumotlari', {
            'fields': ('full_name', 'phone_number', 'email')
        }),
        ('Test malumotlari', {
            'fields': ('test',)
        }),
        ('Status', {
            'fields': ('status', 'payment_status')
        }),
        ('Qoshimcha', {
            'fields': ('notes', 'registered_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    date_hierarchy = 'registered_at'
    ordering = ['-registered_at']
    list_per_page = 25
    actions = ['mark_as_confirmed', 'mark_as_cancelled', 'mark_as_paid']
    
    def test_info(self, obj):
        return format_html(
            '<strong>{}</strong><br><small>{}</small>',
            obj.test.subject,
            obj.test.date.strftime('%d.%m.%Y %H:%M')
        )
    test_info.short_description = 'Test'
    
    def colored_status(self, obj):
        status_colors = {
            'pending': ('Kutilmoqda', 'orange'),
            'confirmed': ('Tasdiqlangan', 'green'),
            'cancelled': ('Bekor qilingan', 'red'),
            'completed': ('Yakunlangan', 'blue'),
        }
        label, color = status_colors.get(obj.status, (obj.status, 'gray'))
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            label
        )
    colored_status.short_description = 'Status'
    colored_status.admin_order_field = 'status'
    
    def colored_payment(self, obj):
        if obj.payment_status:
            return format_html('<span style="color: green; font-weight: bold;">Tolagan</span>')
        else:
            return format_html('<span style="color: red; font-weight: bold;">Tolamagan</span>')
    colored_payment.short_description = 'Tolov'
    colored_payment.admin_order_field = 'payment_status'
    
    def mark_as_confirmed(self, request, queryset):
        updated = queryset.update(status='confirmed')
        self.message_user(request, '{} ta royxat tasdiqlandi.'.format(updated))
    mark_as_confirmed.short_description = 'Tanlangan royxatlarni tasdiqlash'
    
    def mark_as_cancelled(self, request, queryset):
        updated = queryset.update(status='cancelled')
        self.message_user(request, '{} ta royxat bekor qilindi.'.format(updated))
    mark_as_cancelled.short_description = 'Tanlangan royxatlarni bekor qilish'
    
    def mark_as_paid(self, request, queryset):
        updated = queryset.update(payment_status=True)
        self.message_user(request, '{} ta royxat tolangan deb belgilandi.'.format(updated))
    mark_as_paid.short_description = 'Tolangan deb belgilash'
    
    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.select_related('test', 'test__created_by')
    
    def has_add_permission(self, request):
        return False


admin.site.site_header = "Oquv Markazi Admin Panel"
admin.site.site_title = "Test Tizimi"
admin.site.index_title = "Boshqaruv paneli"