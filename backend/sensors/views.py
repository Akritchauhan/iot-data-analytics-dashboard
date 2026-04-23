from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import SensorData
from .serializers import SensorDataSerializer
import pandas as pd

# POST API → Receive sensor data
@api_view(['POST'])
def receive_sensor_data(request):
    serializer = SensorDataSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"status": "data saved"})
    return Response(serializer.errors)

# GET API → Dashboard data
@api_view(['GET'])
def dashboard_data(request):
    data = SensorData.objects.all().values()
    
    if not data:
        return Response({"message": "No data"})

    df = pd.DataFrame(data)

    return Response({
        "avg_temp": df['temperature'].mean(),
        "max_gas": df['gas'].max(),
        "temps": list(df['temperature']),
        "gas": list(df['gas']),
        "timestamps": list(df['timestamp'])
    })