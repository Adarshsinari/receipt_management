from django.http import JsonResponse
from ..models.receipt import Receipt

def get_receipt_list(request):
    receipts = Receipt.objects.all().order_by('-created_at')
    data = [
        {
            "id": r.id,
            "purchased_at": r.purchased_at,
            "merchant_name": r.merchant_name,
            "total_amount": r.total_amount,
            "file_path": r.file_path.url if r.file_path else None,
            "created_at": r.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "updated_at": r.updated_at.strftime("%Y-%m-%d %H:%M:%S"),
        }
        for r in receipts
    ]
    return JsonResponse({"receipts": data})

def get_receipt(request, receipt_id):
    try:
        id = int(receipt_id)
    except ValueError:
        return JsonResponse({"error": "Receipt ID must be an integer."}, status=400)
    
    receipt = Receipt.objects.get(id=id)

    if not receipt:
        return JsonResponse({"error": "Receipt ID does not exist."}, status=400)
    
    data = {
            "id": receipt.id,
            "purchased_at": receipt.purchased_at,
            "merchant_name": receipt.merchant_name,
            "total_amount": receipt.total_amount,
            "file_path": receipt.file_path.url if receipt.file_path else None,
            "created_at": receipt.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "updated_at": receipt.updated_at.strftime("%Y-%m-%d %H:%M:%S"),
        }
    return JsonResponse(data)