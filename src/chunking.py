import glob
import os


def chunk_contract(text, vendor_id):
    """Split one contract into sections, adding the contract title to each."""
    title, *sections = text.split("\n## ")
    title = title.replace("# ", "", 1).strip()

    chunks = []
    for section in sections:
        heading, body = section.split("\n", 1)
        chunks.append({
            "id": f"{vendor_id}-{heading.lower().replace(' ', '-')}",
            "vendor_id": vendor_id,
            "section": heading,
            "text": f"{title}\n{heading}: {body.strip()}",
        })
    return chunks


def chunk_all(contracts_dir):
    chunks = []
    for path in sorted(glob.glob(f"{contracts_dir}/*.md")):
        vendor_id = os.path.splitext(os.path.basename(path))[0]
        with open(path, encoding="utf-8") as f:
            chunks.extend(chunk_contract(f.read(), vendor_id))
    return chunks
