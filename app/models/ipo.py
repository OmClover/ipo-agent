from typing import Optional

from pydantic import BaseModel, Field, field_validator


class IPO(BaseModel):
    company_name: str = Field(min_length=2)
    symbol: Optional[str] = None
    ipo_type: Optional[str] = None
    exchange: Optional[str] = None
    price_band_low: Optional[float] = Field(default=None, ge=0)
    price_band_high: Optional[float] = Field(default=None, ge=0)
    issue_size_crore: Optional[float] = Field(default=None, ge=0)
    opening_date: Optional[str] = None
    closing_date: Optional[str] = None
    listing_date: Optional[str] = None
    fresh_issue_crore: Optional[float] = Field(default=None, ge=0)
    offer_for_sale_crore: Optional[float] = Field(default=None, ge=0)
    lot_size: Optional[int] = Field(default=None, gt=0)
    drhp_url: Optional[str] = None
    rhp_url: Optional[str] = None
    status: str = "Unverified"
    source_urls: list[str] = Field(default_factory=list)
    source_notes: Optional[str] = None

    @field_validator("source_urls")
    @classmethod
    def clean_sources(cls, value):
        return list(dict.fromkeys(url.strip() for url in value if isinstance(url, str) and url.strip().startswith(("https://", "http://"))))
