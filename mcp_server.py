import os
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"  # use the model already on this computer

import pandas as pd
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from src.search import search
from src.vector_store import get_collection, load_model

ROOT = Path(__file__).parent
spend = pd.read_csv(ROOT / "data/gold/vendor_spend.csv")
collection = get_collection(str(ROOT / "data/chroma"))
model = load_model()

mcp = MCPServer("invoice-lakehouse")


@mcp.tool()
def search_contracts(question: str, vendor_id: str) -> list[dict]:
    """Find sections of one supplier's contract: payment terms, late payment,
    delivery, warranty and termination. For several vendors, call once per vendor.
    vendor_id looks like V001. Name the section id as the source in your answer."""
    vendor_id = vendor_id.strip().upper()
    if vendor_id not in set(spend["vendor_id"]):
        raise ToolError(f"Unknown vendor {vendor_id}. Use an ID from V001 to V020.")
    return search(collection, model, question, vendor_id=vendor_id)


@mcp.tool()
def get_vendor_spend(vendor_id: str = "") -> list[dict]:
    """Get invoice count, total spend and average invoice for one vendor, from
    valid invoices dated January to November 2026. Leave vendor_id empty to list
    all vendors with their names, highest spend first."""
    vendor_id = vendor_id.strip().upper()
    if not vendor_id:
        return spend.sort_values("total_spend", ascending=False).to_dict("records")
    rows = spend[spend["vendor_id"] == vendor_id]
    if rows.empty:
        raise ToolError(f"Unknown vendor {vendor_id}. Use an ID from V001 to V020.")
    return rows.to_dict("records")


if __name__ == "__main__":
    mcp.run()