## Project Setup
1. Add GROQ_API_KEY in secrets.py file.
2. Run env\Scripts\activate in terminal.
3. Do pip install.
4. Run python manage.py runserver to launch project.

## API's
1. GET http://localhost:8000/receipts 
   This API doesn't have UI, call this directly from browser.
   Will get list of all receipts.

   Response:
   ## success(200)
   {
    "receipts": [
        {
        "id": 4,
        "purchased_at": "2024-05-24T08:11:59Z",
        "merchant_name": "McD",
        "total_amount": "12.00",
        "file_path": "/media/receipts/mcdonald_20240529.pdf",
        "created_at": "2025-11-07 18:52:46",
        "updated_at": "2025-11-07 18:52:46"
        }
    ]
   }

2. GET http://localhost:8000/receipts/{{id}}/
   This API doesn't have UI, call this directly from browser.
   Params: id: reciept id
   Will get details of specific receipt.

   Response:
   ## success(200)
   {
    "id": 1,
    "purchased_at": "2024-03-26T11:31:00Z",
    "merchant_name": "Lucky LDule FTsh Shack",
    "total_amount": "22.00",
    "file_path": "/media/receipts/luckylouie_20240529_001.pdf",
    "created_at": "2025-11-07 18:35:37",
    "updated_at": "2025-11-07 18:35:37"
   }

3. POST http://localhost:8000/upload
   This can be called from UI.
   Form body:
   {
    receipt : {{pdf_file}}
   }

   Response:
   ## success(200)
   {
    "message": "File uploaded successfully!",
    "file_url": "/media/IFB_CnoqPQB.pdf"
   }

4. POST http://localhost:8000/validate
   This can be called from UI.
   Form body:
   {
    id : {{id}}
   }

   Response:
   ## success(200)
   {
    "message": "PDF validation successful!"
   }
   ## error(400)
   {
    "error": "File content is not a valid PDF.",
    "invalid_reason": "Detected file type: image/jpeg"
   }

5. POST http://localhost:8000/process
   This can be called from UI.
   Form body:
   {
    id : {{id}}
   }

   Response:
   ## success(200)
   {
    "message": "Processed successfully."
   }

   ## error(400)
   {
    "error": "Could not process receipt."
   }