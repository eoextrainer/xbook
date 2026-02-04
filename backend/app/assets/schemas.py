from pydantic import BaseModel


class AssetOut(BaseModel):
    assetId: int
    url: str
    type: str
