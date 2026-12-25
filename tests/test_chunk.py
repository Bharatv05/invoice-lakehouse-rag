
# from  src.chunking import chunk_all,chunk_contract

# def test_chunk_contract():
#   text = "# Supplier Contract: ABC Ltd (V001)\n\n## Late Payment\nA penalty of 2% applies.\n\n## Warranty\n6 months.\n"
#   chunks = chunk_contract(text,"v10001")

#   assert chunks[0]["id"] == "v10001-late-payment"
#   assert chunks[0]["vendor_id"] == "v10001"
#   assert chunks[0]["section"] == "Late Payment"

from src.chunking import chunk_contract


def test_chunk_contract():
    text = "# Supplier Contract: ABC Ltd (V001)\n\n## Late Payment\nA penalty of 2% applies.\n\n## Warranty\n6 months.\n"
    chunks = chunk_contract(text, "V001")

    assert len(chunks) == 2
    assert all("ABC Ltd (V001)" in c["text"] for c in chunks)
    assert chunks[0]["id"] == "V001-late-payment"
    assert chunks[0]["vendor_id"] == "V001"
    assert chunks[0]["section"] == "Late Payment"
