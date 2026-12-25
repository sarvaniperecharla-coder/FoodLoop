from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, require_roles
from app.models.user import User
from app.models.ngo import NGO
from app.schemas.ngo import NGOResponse, NGOApprovalDecision

router = APIRouter(
    prefix="/admin",
    tags=["Admin Management"]
)

@router.get("/ngos/pending", response_model=list[NGOResponse])
def get_pending_ngos(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    pending_ngos = db.query(NGO).filter(
        NGO.verification_status == "pending"
    ).all()

    return pending_ngos

# Approve an NGO
@router.patch(
    "/ngos/{ngo_id}/approve",
    response_model=NGOResponse
)
def approve_ngo(
    ngo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    ngo = db.query(NGO).filter(
        NGO.id == ngo_id
    ).first()

    if not ngo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NGO not found"
        )

    if ngo.verification_status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending NGOs can be approved"
        )

    ngo.verification_status = "approved"
    ngo.rejection_reason = None

    db.commit()
    db.refresh(ngo)

    return ngo

# Reject an NGO
@router.patch(
    "/ngos/{ngo_id}/reject",
    response_model=NGOResponse
)
def reject_ngo(
    ngo_id: int,
    decision: NGOApprovalDecision,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    ngo = db.query(NGO).filter(
        NGO.id == ngo_id
    ).first()

    if not ngo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NGO not found"
        )

    if ngo.verification_status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending NGOs can be rejected"
        )

    if decision.status != "rejected":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This endpoint only supports rejection"
        )

    ngo.verification_status = "rejected"
    ngo.rejection_reason = decision.rejection_reason.strip()

    db.commit()
    db.refresh(ngo)

    return ngo