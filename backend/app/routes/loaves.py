from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.deps import current_user, get_db, require_writer
from app.models import Loaf, User
from app.schemas import LoafIn, LoafOut, LoafUpdate

router = APIRouter(prefix="/api/loaves", dependencies=[Depends(current_user)])

LoafId = Annotated[int, Path(ge=1, le=2**31 - 1)]


def get_loaf_or_404(db: Session, loaf_id: int) -> Loaf:
    loaf = db.get(Loaf, loaf_id)
    if loaf is None:
        raise HTTPException(status_code=404, detail="No such loaf")
    return loaf


@router.get("", response_model=list[LoafOut])
def list_loaves(db: Session = Depends(get_db)):
    # id breaks ties: loaves made in one transaction share the same created_at.
    return db.scalars(select(Loaf).order_by(Loaf.created_at.desc(), Loaf.id.desc())).all()


@router.get("/{loaf_id}", response_model=LoafOut)
def read_loaf(loaf_id: LoafId, db: Session = Depends(get_db)):
    return get_loaf_or_404(db, loaf_id)


@router.post("", response_model=LoafOut, status_code=201)
def create_loaf(body: LoafIn, user: User = Depends(require_writer), db: Session = Depends(get_db)):
    loaf = Loaf(**body.model_dump(), author_id=user.id)
    db.add(loaf)
    db.commit()
    db.refresh(loaf)
    return loaf


@router.patch("/{loaf_id}", response_model=LoafOut, dependencies=[Depends(require_writer)])
def update_loaf(loaf_id: LoafId, body: LoafUpdate, db: Session = Depends(get_db)):
    loaf = get_loaf_or_404(db, loaf_id)
    # Safe: LoafUpdate forbids unknown keys and rejects null on required fields.
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(loaf, field, value)
    db.commit()
    db.refresh(loaf)
    return loaf


@router.delete("/{loaf_id}", status_code=204, dependencies=[Depends(require_writer)])
def delete_loaf(loaf_id: LoafId, db: Session = Depends(get_db)):
    db.delete(get_loaf_or_404(db, loaf_id))
    db.commit()
