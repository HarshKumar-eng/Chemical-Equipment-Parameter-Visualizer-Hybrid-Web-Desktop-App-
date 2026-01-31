from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status
from django.db.models import Avg, Count
from django.http import FileResponse
from .models import Dataset, Equipment
from .serializers import DatasetSerializer, EquipmentSerializer
import pandas as pd
import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

class UploadView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({"error": "No file provided"}, status=status.HTTP_400_BAD_REQUEST)

        filename = file_obj.name
        if not filename.endswith('.csv'):
            return Response({"error": "File must be a CSV"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Parse CSV
            df = pd.read_csv(file_obj)
            required_columns = ['Equipment Name', 'Type', 'Flowrate', 'Pressure', 'Temperature']
            if not all(col in df.columns for col in required_columns):
                return Response({"error": f"Missing columns. Required: {required_columns}"}, status=status.HTTP_400_BAD_REQUEST)

            # Save Dataset
            file_obj.seek(0) # Reset pointer
            dataset = Dataset.objects.create(file=file_obj)

            # Save Equipment
            equipment_list = []
            for _, row in df.iterrows():
                equipment_list.append(Equipment(
                    dataset=dataset,
                    name=row['Equipment Name'],
                    type=row['Type'],
                    flowrate=row['Flowrate'],
                    pressure=row['Pressure'],
                    temperature=row['Temperature']
                ))
            Equipment.objects.bulk_create(equipment_list)

            # Prune old datasets (Keep last 5)
            datasets = Dataset.objects.order_by('-uploaded_at')
            if datasets.count() > 5:
                to_delete = datasets[5:]
                for ds in to_delete:
                    ds.file.delete() # Delete file
                    ds.delete() # Delete record

            return Response(DatasetSerializer(dataset).data, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class HistoryView(APIView):
    def get(self, request):
        datasets = Dataset.objects.order_by('-uploaded_at')
        serializer = DatasetSerializer(datasets, many=True)
        return Response(serializer.data)

class SummaryView(APIView):
    def get(self, request, dataset_id=None):
        if dataset_id:
            try:
                dataset = Dataset.objects.get(id=dataset_id)
            except Dataset.DoesNotExist:
                return Response({"error": "Dataset not found"}, status=status.HTTP_404_NOT_FOUND)
        else:
            dataset = Dataset.objects.last()
            if not dataset:
                return Response({"error": "No datasets available"}, status=status.HTTP_404_NOT_FOUND)

        equipment = Equipment.objects.filter(dataset=dataset)
        total_count = equipment.count()
        avg_pressure = equipment.aggregate(Avg('pressure'))['pressure__avg']
        avg_temp = equipment.aggregate(Avg('temperature'))['temperature__avg']
        
        type_dist_query = equipment.values('type').annotate(count=Count('id'))
        type_dist = {item['type']: item['count'] for item in type_dist_query}
        
        data = {
            "dataset_id": dataset.id,
            "filename": dataset.filename,
            "total_count": total_count,
            "avg_pressure": avg_pressure,
            "avg_temperature": avg_temp,
            "type_distribution": type_dist,
            "raw_data": EquipmentSerializer(equipment, many=True).data
        }
        return Response(data)

class PDFReportView(APIView):
    def get(self, request, dataset_id):
        try:
            dataset = Dataset.objects.get(id=dataset_id)
        except Dataset.DoesNotExist:
            return Response({"error": "Dataset not found"}, status=status.HTTP_404_NOT_FOUND)
            
        equipment = Equipment.objects.filter(dataset=dataset)
        avg_pressure = equipment.aggregate(Avg('pressure'))['pressure__avg']
        avg_temp = equipment.aggregate(Avg('temperature'))['temperature__avg']
        type_dist_query = equipment.values('type').annotate(count=Count('id'))

        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        
        p.setFont("Helvetica-Bold", 16)
        p.drawString(50, height - 50, f"Summary Report: {dataset.filename}")
        
        p.setFont("Helvetica", 12)
        y = height - 80
        p.drawString(50, y, f"Total Equipment: {equipment.count()}")
        y -= 20
        p.drawString(50, y, f"Average Pressure: {avg_pressure:.2f}")
        y -= 20
        p.drawString(50, y, f"Average Temperature: {avg_temp:.2f}")
        y -= 40
        
        p.setFont("Helvetica-Bold", 14)
        p.drawString(50, y, "Type Distribution:")
        y -= 20
        p.setFont("Helvetica", 12)
        
        for item in type_dist_query:
            p.drawString(70, y, f"{item['type']}: {item['count']}")
            y -= 20
            
        p.showPage()
        p.save()
        
        buffer.seek(0)
        return FileResponse(buffer, as_attachment=True, filename=f"report_{dataset.id}.pdf")

class DeleteDatasetView(APIView):
    def delete(self, request, dataset_id):
        try:
            dataset = Dataset.objects.get(id=dataset_id)
            dataset.file.delete()
            dataset.delete()
            return Response({"message": "Dataset deleted successfully"}, status=status.HTTP_204_NO_CONTENT)
        except Dataset.DoesNotExist:
            return Response({"error": "Dataset not found"}, status=status.HTTP_404_NOT_FOUND)
