from google.genai import types

from src.search import find_vendor, search

LLM_NAME = "gemini-3.5-flash-lite"

RULES = """You answer questions about supplier contracts.
Use only the contract sections you are given.
If they do not contain the answer, reply exactly: I couldn't find that in the contracts.
Answer in one short sentence, then add the id of the section you used, like [V001-delivery]."""


def build_prompt(question, hits):
    sections = "\n\n".join(f"[{h['id']}]\n{h['text']}" for h in hits)
    return f"Contract sections:\n\n{sections}\n\nQuestion: {question}"


def ask(gemini, collection, model, question):
    """Find the right contract sections and let Gemini answer from them."""
    vendor_id = find_vendor(question)
    if vendor_id is None:
        return "Please name one vendor by ID, such as V001."

    hits = search(collection, model, question, vendor_id=vendor_id)
    response = gemini.models.generate_content(
        model=LLM_NAME,
        contents=build_prompt(question, hits),
        config=types.GenerateContentConfig(system_instruction=RULES),
    )
    return response.text
