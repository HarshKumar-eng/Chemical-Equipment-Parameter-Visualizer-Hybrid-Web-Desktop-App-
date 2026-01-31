from django.urls import path
from .views import UploadView, HistoryView, SummaryView, PDFReportView, DeleteDatasetView

urlpatterns = [
    path('upload/', UploadView.as_view(), name='upload'),
    path('history/', HistoryView.as_view(), name='history'),
    path('summary/', SummaryView.as_view(), name='summary'), # Latest
    path('summary/<int:dataset_id>/', SummaryView.as_view(), name='summary_detail'),
    path('report/<int:dataset_id>/', PDFReportView.as_view(), name='report_pdf'),
    path('delete/<int:dataset_id>/', DeleteDatasetView.as_view(), name='delete_dataset'),
]
