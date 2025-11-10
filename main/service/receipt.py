import os, json
from django.conf import settings
from langchain_groq import ChatGroq
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.prompts import ChatPromptTemplate
from main.models.receipt_file import ReceiptFile
from main.secret import GROQ_API_KEY
from pydantic import BaseModel, Field
from typing import Optional

def processReceipt(receipt_id):
    try:
        receipt = ReceiptFile.objects.get(id=receipt_id)
    except ReceiptFile.DoesNotExist:
        return {"status": "error", "reason": "Receipt not found"}
    
    # Extract text from PDF using LangChain's PyPDFLoader.
    file_path = os.path.join(settings.MEDIA_ROOT, str(receipt.file_path))
    if not os.path.exists(file_path):
        return {"status": "error", "reason": "Receipt file not found"}

    loader = PyPDFLoader(file_path)
    pages = loader.load()
    text = "\n".join([page.page_content for page in pages])


    # Use LangChain LLM to extract structured receipt info.
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        groq_api_key=GROQ_API_KEY
    )
    
    prompt = ChatPromptTemplate.from_template("""
    You are a receipt parser. Extract these fields from the given receipt text:
    - Merchant name
    - Date and time of purchase in this format YYYY-MM-DD HH:MM[:ss[.uuuuuu]][TZ]
    - Total amount only give integer value

    Respond only in JSON with keys:
    merchant_name, purchased_at, total_amount.

    Receipt text:
    {text}
    """)

    # Define llm response structure.
    class Transaction(BaseModel):
        """Data model for a single transaction record."""
        merchant_name: Optional[str] = Field(
            None,
            description="The name of the merchant where the purchase was made."
        )
        purchased_at: Optional[str] = Field(
            None,
            description="The exact date and time of the transaction in YYYY-MM-DD HH:MM:SS format."
        )
        total_amount: Optional[int] = Field(
            None,
            description="The total monetary value of the transaction."
        )

    # llm call
    structured_chain = llm.with_structured_output(Transaction)
    chain = prompt | structured_chain
    response = chain.invoke({"text": text})

    return response
