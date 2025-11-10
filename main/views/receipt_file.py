# Create your views here.
import os
import magic
from django.http import JsonResponse
from django.shortcuts import render
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from ..models.receipt_file import ReceiptFile
from ..models.receipt import Receipt
from main.service.receipt import processReceipt
from datetime import datetime


def index(request):
    return render(request, 'index.html')

def upload(request):
    if request.method == 'POST' and request.FILES.get('receipt'):
        pdf_file = request.FILES['receipt']

        # Validate that it's a PDF
        if not pdf_file.name.lower().endswith('.pdf'):
            return JsonResponse({"error": "Only PDF files are allowed!"}, status=400)
        
        # upload file 
        fs = FileSystemStorage()
        filename = fs.save(pdf_file.name, pdf_file)
        file_url = fs.url(filename)

        # Save file in db
        receipt_file = ReceiptFile(file_name=pdf_file.name)
        receipt_file.file_path = pdf_file
        receipt_file.is_valid = True
        receipt_file.invalid_reason = ""
        receipt_file.save()
        
        return JsonResponse({"message": "File uploaded successfully!", "file_url": file_url})

    return JsonResponse({"error": "No file uploaded."}, status=400)

def get_receipt_list(request):
    receipts = ReceiptFile.objects.all().order_by('-created_at')
    data = [
        {
            "id": r.id,
            "file_name": r.file_name,
            "file_url": r.file_path.url if r.file_path else None,
            "is_valid": r.is_valid,
            "invalid_reason": r.invalid_reason,
            "is_processed": r.is_processed,
            "created_at": r.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "updated_at": r.updated_at.strftime("%Y-%m-%d %H:%M:%S")
        }
        for r in receipts
    ]
    return JsonResponse({"receipts": data})

def validate(request):

    if request.method != "POST":
        return JsonResponse({"error": "Only POST method is allowed."}, status=405)

    receipt_id = request.POST.get('id') or None

    try:
        receipt_file = ReceiptFile.objects.get(id=receipt_id)
    except ReceiptFile.DoesNotExist:
        return JsonResponse({"error": "Receipt not found."}, status=404)
    
    file_path = os.path.join(settings.MEDIA_ROOT, str(receipt_file.file_path))

    # If file missing from disk
    if not os.path.exists(file_path):
        receipt_file.is_valid = False
        receipt_file.invalid_reason = "File missing from server."
        receipt_file.save()
        return JsonResponse({"error": "File missing from server."}, status=400)
    
    # Check file content type
    try:
        mime = magic.Magic(mime=True)
        with open(file_path, 'rb') as f:
            file_type = mime.from_buffer(f.read(2048))

        if file_type != "application/pdf":
            receipt_file.is_valid = False
            receipt_file.invalid_reason = f"Detected file type: {file_type}"
            receipt_file.save()
            return JsonResponse({
                "error": "File content is not a valid PDF.",
                "invalid_reason": receipt_file.invalid_reason
            }, status=400)
    except ImportError:
        return JsonResponse({
                "error": "Internal Error"
            }, status=500)
    
    return JsonResponse({
        "message": "PDF validation successful!"
    })

def process(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST method is allowed."}, status=405)

    receipt_id = request.POST.get('id')

    if not receipt_id:
        return JsonResponse({"error": "Receipt ID not provided."}, status=400)
    
    try:
        receipt_id = int(receipt_id)
    except ValueError:
        return JsonResponse({"error": "Receipt ID must be an integer."}, status=400)

    try:
        receipt_file = ReceiptFile.objects.get(id=receipt_id)
    except ReceiptFile.DoesNotExist:
        return JsonResponse({"error": f"Receipt with ID {receipt_id} not found."}, status=404)
    
    if receipt_file.is_processed:
        return JsonResponse({"error": "Receipt ID is already processed."}, status=400)
    
    # Process receipt
    data = processReceipt(int(receipt_id))
    
    if not data.total_amount or not data.purchased_at or not data.merchant_name:
        return JsonResponse({"error": "Could not process receipt."}, status=400)
        
    # Add in receipt 
    receipt = Receipt(merchant_name=data.merchant_name)
    receipt.total_amount =  data.total_amount
    receipt.purchased_at = data.purchased_at
    receipt.file_path = receipt_file.file_path
    receipt.save()
    
    # Update receipt_file record as processed
    receipt_file.is_processed = True
    receipt_file.save()

    return JsonResponse({
        "message": "Processed successfully."
    })