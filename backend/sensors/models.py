from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class SensorData(models.Model):
    SENSOR_TYPES = [
        ('TEMP', 'Temperature'),
        ('GAS', 'Gas'),
        ('HUM', 'Humidity'),
        ('PRES', 'Pressure'),
        ('LIGHT', 'Light'),
        ('MOTION', 'Motion'),
    ]

    sensor_id = models.CharField(
        max_length=50,
        help_text="Unique identifier for the sensor device"
    )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        help_text="Time when the data was recorded"
    )
    sensor_type = models.CharField(
        max_length=10,
        choices=SENSOR_TYPES,
        default='TEMP',
        help_text="Type of sensor measurement"
    )
    temperature = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(-100), MaxValueValidator(100)],
        help_text="Temperature in Celsius"
    )
    gas = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text="Gas concentration level"
    )
    humidity = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Humidity percentage"
    )
    pressure = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text="Pressure in hPa"
    )
    light_level = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text="Light intensity level"
    )
    motion_detected = models.BooleanField(
        default=False,
        help_text="Whether motion was detected"
    )
    location = models.CharField(
        max_length=100,
        blank=True,
        help_text="Physical location of the sensor"
    )
    battery_level = models.FloatField(
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Battery level percentage"
    )

    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Sensor Data"
        verbose_name_plural = "Sensor Data"
        indexes = [
            models.Index(fields=['sensor_id', 'timestamp']),
            models.Index(fields=['sensor_type', 'timestamp']),
        ]

    def __str__(self):
        return f"{self.sensor_id} - {self.sensor_type} at {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"

    def get_value(self):
        """Return the primary measurement value based on sensor type"""
        value_map = {
            'TEMP': self.temperature,
            'GAS': self.gas,
            'HUM': self.humidity,
            'PRES': self.pressure,
            'LIGHT': self.light_level,
            'MOTION': self.motion_detected,
        }
        return value_map.get(self.sensor_type)

    def is_anomalous(self, threshold=2.0):
        """Check if the current reading is anomalous based on recent data"""
        # This would require more complex logic with historical data
        # For now, return False
        return False

    @classmethod
    def get_latest_reading(cls, sensor_id, sensor_type=None):
        """Get the latest reading for a specific sensor"""
        queryset = cls.objects.filter(sensor_id=sensor_id)
        if sensor_type:
            queryset = queryset.filter(sensor_type=sensor_type)
        return queryset.first()

    @classmethod
    def get_average_reading(cls, sensor_id, sensor_type, hours=24):
        """Get average reading for a sensor over the last N hours"""
        from django.utils import timezone
        from django.db.models import Avg

        time_threshold = timezone.now() - timezone.timedelta(hours=hours)
        return cls.objects.filter(
            sensor_id=sensor_id,
            sensor_type=sensor_type,
            timestamp__gte=time_threshold
        ).aggregate(avg_value=Avg('temperature' if sensor_type == 'TEMP' else 'gas'))['avg_value']