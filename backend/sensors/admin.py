from django.contrib import admin
from django.db.models import Avg, Count
from django.utils import timezone
from .models import SensorData


@admin.register(SensorData)
class SensorDataAdmin(admin.ModelAdmin):
    # List view configuration
    list_display = (
        'sensor_id',
        'sensor_type',
        'timestamp',
        'get_value_display',
        'location',
        'battery_level',
        'motion_detected'
    )

    list_filter = (
        'sensor_type',
        'motion_detected',
        'timestamp',
        'location',
        'sensor_id'
    )

    search_fields = (
        'sensor_id',
        'location',
        'sensor_type'
    )

    date_hierarchy = 'timestamp'

    ordering = ('-timestamp',)

    # Form configuration
    fieldsets = (
        ('Sensor Information', {
            'fields': ('sensor_id', 'sensor_type', 'location', 'timestamp')
        }),
        ('Measurements', {
            'fields': (
                'temperature',
                'gas',
                'humidity',
                'pressure',
                'light_level',
                'motion_detected'
            ),
            'classes': ('collapse',)
        }),
        ('Device Status', {
            'fields': ('battery_level',),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ('timestamp',)

    # Custom display methods
    def get_value_display(self, obj):
        """Display the primary measurement value with appropriate units"""
        value = obj.get_value()
        if value is None:
            return '-'

        sensor_units = {
            'TEMP': f'{value}°C',
            'GAS': f'{value} ppm',
            'HUM': f'{value}%',
            'PRES': f'{value} hPa',
            'LIGHT': f'{value} lux',
            'MOTION': 'Detected' if value else 'No',
        }
        return sensor_units.get(obj.sensor_type, str(value))

    get_value_display.short_description = 'Value'
    get_value_display.admin_order_field = 'temperature'  # Default ordering

    # Custom actions
    actions = ['mark_motion_false', 'export_selected']

    def mark_motion_false(self, request, queryset):
        """Mark selected motion sensors as not detecting motion"""
        updated = queryset.filter(sensor_type='MOTION').update(motion_detected=False)
        self.message_user(
            request,
            f'{updated} motion sensor(s) marked as not detecting motion.'
        )
    mark_motion_false.short_description = 'Mark selected motion sensors as inactive'

    def export_selected(self, request, queryset):
        """Export selected records (placeholder for future implementation)"""
        self.message_user(
            request,
            f'Export functionality for {queryset.count()} records would be implemented here.'
        )
    export_selected.short_description = 'Export selected records'

    # Performance optimizations
    list_per_page = 50
    list_max_show_all = 200

    # Custom queryset methods for better performance
    def get_queryset(self, request):
        return super().get_queryset(request).select_related()

    # Custom admin stats in changelist view
    def changelist_view(self, request, extra_context=None):
        response = super().changelist_view(request, extra_context)

        if hasattr(response, 'context_data'):
            queryset = self.get_queryset(request)

            # Add some statistics to the context
            extra_context = extra_context or {}
            extra_context.update({
                'total_sensors': queryset.values('sensor_id').distinct().count(),
                'total_readings': queryset.count(),
                'sensor_types_count': queryset.values('sensor_type').annotate(
                    count=Count('id')
                ).order_by('-count'),
                'recent_readings': queryset.filter(
                    timestamp__gte=timezone.now() - timezone.timedelta(hours=1)
                ).count(),
            })
            response.context_data.update(extra_context)

        return response