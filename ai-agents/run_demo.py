"""Deterministic tool-use demo: validate, call, handle failure, respond."""
from typing import Protocol
from pydantic import BaseModel, Field, ValidationError

class UserRequest(BaseModel):
    asset: str = Field(min_length=2, max_length=12, pattern=r"^[A-Z0-9]+$")

class MarketTool(Protocol):
    def get_quote(self, asset: str) -> dict[str, float]: ...

class DemoMarketTool:
    """Local fixture, not a live exchange integration."""
    def get_quote(self, asset: str) -> dict[str, float]:
        sample = {"ETH": 3250.00, "BTC": 94000.00}
        if asset not in sample:
            raise LookupError(f"No demo quote is configured for {asset}.")
        return {"price_usd": sample[asset]}

def run_agent(raw_asset: str, tool: MarketTool) -> str:
    try:
        request = UserRequest(asset=raw_asset.strip().upper())
        quote = tool.get_quote(request.asset)
        price = quote["price_usd"]
        if not isinstance(price, (int, float)) or price <= 0:
            raise ValueError("Tool returned an invalid price.")
        return f"Demo quote for {request.asset}: \u0024{price:,.2f} USD. Verify with a live provider before making decisions."
    except (ValidationError, LookupError, KeyError, TypeError, ValueError) as exc:
        return f"Request could not be completed safely: {exc}"

if __name__ == "__main__":
    print(run_agent("ETH", DemoMarketTool()))
    print(run_agent("UNKNOWN", DemoMarketTool()))
