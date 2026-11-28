from fastapi import APIRouter, Depends
from sqlalchemy import delete, select
from sqlalchemy.orm import Session
from db import get_db
from db_models import MetalEntry, User
from routers.auth import current_user
from services import pricing
from models import MetalItem, MetalPosition
from services.messages import http_error

router = APIRouter(prefix="/metals", tags=["metals"])


def _metals(db: Session, user: User) -> list[MetalEntry]:
    return list(db.scalars(select(MetalEntry).where(MetalEntry.user_id == user.id)))


def _own_metal(db: Session, user: User, metal_id: str) -> MetalEntry | None:
    return db.scalar(select(MetalEntry).where(MetalEntry.id == metal_id, MetalEntry.user_id == user.id))


@router.get("/prices")
def get_metal_prices(user: User = Depends(current_user)):
    eurusd = pricing.forex_rate("EUR", "USD")
    prices = {}
    for metal in ("gold", "silver"):
        spot = pricing.spot_usd_oz(metal)
        for currency in ("USD", "EUR"):
            for unit in ("oz", "g"):
                prices[f"{metal}_{currency.lower()}_{unit}"] = pricing.metal_price(spot, unit, currency, eurusd)
    return prices


@router.get("", response_model=list[MetalPosition])
def get_metals(user: User = Depends(current_user), db: Session = Depends(get_db)):
    data = _metals(db, user)
    if not data:
        return []

    eurusd = pricing.forex_rate("EUR", "USD") if any(pos.currency == "EUR" for pos in data) else None
    spots = {metal: pricing.spot_usd_oz(metal) for metal in {pos.metal for pos in data}}

    return [
        MetalPosition(
            id=pos.id,
            metal=pos.metal,
            amount=pos.amount,
            unit=pos.unit,
            avg_price=pos.avg_price,
            currency=pos.currency,
            **pricing.valuation(pos.amount, pos.avg_price, pricing.metal_price(spots[pos.metal], pos.unit, pos.currency, eurusd)),
        )
        for pos in data
    ]

@router.post("")
def add_metal(item: MetalItem, user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.add(MetalEntry(
        user_id=user.id,
        metal=item.metal,
        amount=item.amount,
        unit=item.unit,
        avg_price=item.avg_price,
        currency=item.currency,
    ))
    db.commit()
    return {"ok": True}


@router.put("/{metal_id}")
def update_metal(
    metal_id: str, item: MetalItem,
    user: User = Depends(current_user), db: Session = Depends(get_db),
):
    pos = _own_metal(db, user, metal_id)
    if pos is None:
        raise http_error(404, "position_not_found")
    pos.metal = item.metal
    pos.amount = item.amount
    pos.unit = item.unit
    pos.avg_price = item.avg_price
    pos.currency = item.currency
    db.commit()
    return {"ok": True}


@router.delete("/{metal_id}")
def remove_metal(metal_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.execute(delete(MetalEntry).where(MetalEntry.id == metal_id, MetalEntry.user_id == user.id))
    db.commit()
    return {"ok": True}
