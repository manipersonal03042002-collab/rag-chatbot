from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from app.services.rag import RAGService
from app.db.mongo import get_database
from typing import List
import os
import uuid
from bson import ObjectId
from pathlib import Path
from app.core.config import get_settings

settings = get_settings()
router = APIRouter()
rag_service = RAGService()

UPLOAD_DIR = "uploaded_documents"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db = Depends(get_database)
):
    """Upload and index a document for RAG"""
    try:
        # Validate file type
        allowed_extensions = ['.pdf', '.txt', '.md', '.docx']
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file_ext} not supported. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Save file
        file_id = str(uuid.uuid4())
        file_path = os.path.join(UPLOAD_DIR, f"{file_id}_{file.filename}")
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Index document
        if file_ext == '.txt' or file_ext == '.md':
            with open(file_path, 'r', encoding='utf-8') as f:
                text_content = f.read()
                
            # Add to RAG system
            await rag_service.add_document(
                text=text_content,
                metadata={
                    "id": file_id,
                    "filename": file.filename,
                    "source": file.filename,
                    "type": file_ext
                }
            )
        elif file_ext == '.pdf':
            # Basic PDF text extraction (requires pypdf)
            try:
                from pypdf import PdfReader
                reader = PdfReader(file_path)
                text_content = ""
                for page in reader.pages:
                    text_content += page.extract_text() + "\n"
                
                await rag_service.add_document(
                    text=text_content,
                    metadata={
                        "id": file_id,
                        "filename": file.filename,
                        "source": file.filename,
                        "type": file_ext
                    }
                )
            except ImportError:
                print("⚠️  pypdf not installed. Skipping PDF indexing.")
            except Exception as e:
                print(f"❌ PDF indexing error: {e}")
        
        return {
            "filename": file.filename,
            "file_id": file_id,
            "status": "indexed",
            "message": "Document uploaded and indexed successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list")
async def list_documents(db = Depends(get_database)):
    """List all uploaded documents"""
    try:
        files = []
        if os.path.exists(UPLOAD_DIR):
            for filename in os.listdir(UPLOAD_DIR):
                file_path = os.path.join(UPLOAD_DIR, filename)
                file_size = os.path.getsize(file_path)
                
                # Extract ID and original filename
                if '_' in filename:
                    file_id, original_name = filename.split('_', 1)
                else:
                    file_id = filename
                    original_name = filename
                    
                files.append({
                    "id": file_id,
                    "filename": original_name,
                    "size": file_size,
                    "status": "indexed"
                })
        return {"documents": files}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{file_id}")
async def delete_document(file_id: str):
    """Delete a document"""
    try:
        # Delete from ChromaDB vector store
        try:
            from app.db.chroma import get_chroma_collection
            collection = get_chroma_collection()
            collection.delete(ids=[file_id])
            print(f"✅ Deleted document from ChromaDB: {file_id}")
        except Exception as e:
            print(f"⚠️ Could not delete from ChromaDB: {e}")
        
        # Delete physical file - find file with this ID
        if os.path.exists(UPLOAD_DIR):
            for filename in os.listdir(UPLOAD_DIR):
                if filename.startswith(file_id):
                    file_path = os.path.join(UPLOAD_DIR, filename)
                    os.remove(file_path)
                    print(f"✅ Deleted file: {filename}")
                    return {"message": "Document deleted successfully", "file_id": file_id}
        
        raise HTTPException(status_code=404, detail="Document not found")
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Delete error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
