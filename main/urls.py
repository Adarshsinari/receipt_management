from django.urls import path
from .views import receipt, receipt_file

urlpatterns = [
    path('', receipt_file.index, name='index'),
    path('upload', receipt_file.upload, name='upload'),
    path('validate', receipt_file.validate, name='validate'),
    path('process', receipt_file.process, name='process'),
    path('receipt_files', receipt_file.get_receipt_list, name='receipt_file_list'),
    path('receipts', receipt.get_receipt_list, name='receipt_list'),
    path('receipts/<int:receipt_id>/', receipt.get_receipt, name='receipt')
]