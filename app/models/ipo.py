from typing import Optional
from pydantic import BaseModel, Field


class IPO(BaseModel):
    company_name: str
    symbol: Optional[str] = None
    ipo_type: Optional[str] = None
    exchange: Optional[str] = None
    price_band_low: Optional[float] = None
    price_band_high: Optional[float] = None
    issue_size_crore: Optional[float] = None
    opening_date: Optional[str] = None
    closing_date: Optional[str] = None
    listing_date: Optional[str] = None
    fresh_issue_crore: Optional[float] = None
    offer_for_sale_crore: Optional[float] = None
    lot_size: Optional[int] = None
    drhp_url: Optional[str] = None
    rhp_url: Optional[str] = None
    status: str = "Unverified"
    source_urls: list[str] = Field(default_factory=list)
    source_notes: Optional[str] = None
