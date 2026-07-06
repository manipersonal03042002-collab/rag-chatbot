import os
import json
from typing import List, Dict
from fastapi import UploadFile, HTTPException
import aiofiles
from pathlib import Path

class DatasetManager:
    def __init__(self, upload_dir: str = "data/uploads", dataset_dir: str = "data/datasets"):
        self.upload_dir = Path(upload_dir)
        self.dataset_dir = Path(dataset_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.dataset_dir.mkdir(parents=True, exist_ok=True)

    async def save_upload(self, file: UploadFile) -> str:
        file_path = self.upload_dir / file.filename
        async with aiofiles.open(file_path, 'wb') as out_file:
            content = await file.read()
            await out_file.write(content)
        return str(file_path)

    def convert_to_jsonl(self, file_path: str, output_name: str) -> str:
        """
        Converts a raw text/PDF file into a JSONL dataset for QLoRA.
        For Phase 1, we will implement a simple text chunker.
        Future: Use LLM to generate Q&A pairs.
        """
        input_path = Path(file_path)
        output_path = self.dataset_dir / f"{output_name}.jsonl"
        
        # Simple text ingestion (Placeholder for complex parsing)
        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                text = f.read()
            
            # Create a simple instruction dataset
            # In real usage, we would split by paragraphs or use an LLM
            chunks = [text[i:i+500] for i in range(0, len(text), 500)]
            
            with open(output_path, 'w', encoding='utf-8') as f:
                for chunk in chunks:
                    entry = {
                        "instruction": "Analyze the following text.",
                        "input": chunk,
                        "output": "This is a segment of the uploaded document."
                    }
                    f.write(json.dumps(entry) + "\n")
            
            return str(output_path)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to process file: {str(e)}")

dataset_manager = DatasetManager()
