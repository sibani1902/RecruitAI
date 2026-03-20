from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import FileResponse
from typing import List, Optional
import os
from database import (
    create_candidate,
    get_all_candidates,
    get_candidate,
    update_candidate,
    delete_candidate,
    get_analytics,
    generate_report_file,
    CandidateUpdateModel
)

router = APIRouter()

@router.get("/candidates", response_model=List[dict])
async def list_candidates():
    candidates = await get_all_candidates()
    return candidates

@router.get("/candidates/{candidate_id}")
async def retrieve_candidate(candidate_id: str):
    candidate = await get_candidate(candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return candidate

@router.get("/candidates/{candidate_id}/transcript")
async def get_candidate_transcript(candidate_id: str):
    candidate = await get_candidate(candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return {"transcript": candidate.get("call_transcript", [])}

@router.post("/candidates")
async def add_candidate(candidate_data: dict):
    # Basic validation
    if "name" not in candidate_data or "phone" not in candidate_data:
        raise HTTPException(status_code=400, detail="Name and phone are required")
    
    candidate_id = await create_candidate(candidate_data)
    return {"message": "Candidate created", "id": candidate_id}

@router.put("/candidates/{candidate_id}")
async def edit_candidate(candidate_id: str, update_data: CandidateUpdateModel):
    # Filter out None values
    update_dict = {k: v for k, v in update_data.dict().items() if v is not None}
    
    success = await update_candidate(candidate_id, update_dict)
    if not success:
        raise HTTPException(status_code=404, detail="Candidate not found or update failed")
    
    return {"message": "Candidate updated successfully"}

@router.delete("/candidates/{candidate_id}")
async def remove_candidate(candidate_id: str):
    success = await delete_candidate(candidate_id)
    if not success:
        raise HTTPException(status_code=404, detail="Candidate not found or delete failed")
    return {"message": "Candidate deleted successfully"}

@router.get("/candidates/{candidate_id}/report/download")
async def download_report(candidate_id: str, format: str = Query("pdf", enum=["pdf", "txt"])):
    file_path = await generate_report_file(candidate_id, format)
    if not file_path:
        raise HTTPException(status_code=404, detail="Candidate not found or report generation failed")
    
    filename = f"Screening_Report_{candidate_id}.{format}"
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="application/pdf" if format == "pdf" else "text/plain"
    )

@router.get("/analytics")
async def retrieve_analytics():
    data = await get_analytics()
    return data
