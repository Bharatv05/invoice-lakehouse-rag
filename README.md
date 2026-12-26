# Invoice Lakehouse with RAG Assistant
 
![tests](https://github.com/Bharatv05/invoice-lakehouse-rag/actions/workflows/tests.yml/badge.svg)
 
A PySpark and Delta Lake pipeline that turns messy supplier invoices into
trusted spend reports, using a Bronze / Silver / Gold design.
An assistant answers questions about supplier contracts with sources, and Claude can
use both through MCP.
 
```mermaid
flowchart LR
    A[Raw CSVs] --> B[Bronze<br/>unchanged copy]
    B --> C[Silver<br/>clean and typed]
    B --> D[Rejected<br/>with reasons]
    C --> E[Gold<br/>spend reports]
```
 
## Results
 
| Check | Result |
|---|---|
| Raw invoice rows | 1,050 |
| Duplicates removed | 50 |
| Valid invoices | 950 |
| Rejected: missing vendor | 30 |
| Rejected: wrong total | 20 |
| Total spend, equal in Silver and Gold | 55,259,184.66 |
 
## Run it
 
Needs Python 3.11 and Java 17.
 
```bash
pip install -r requirements.txt
python -m src.pipeline
python -m pytest -q
```
 
## Gold tables
 
| Table | One row per |
|---|---|
| `vendor_spend` | vendor |
| `monthly_spend` | month |
| `vendor_monthly_spend` | vendor per month |
 
## Design decisions
 
- **Bronze keeps every column as text**, so a bad value is never lost.
- **Bad rows are kept with a reason**, not deleted.
- **Dates in other formats are repaired**, because they are still valid.
- **The change is empty when the previous month has no invoices.** It is not treated as zero spend.
- **Rerunning gives the same result**, so a failed run can be repeated safely.
- **Totals are reconciled and logic is unit tested**, because matching totals prove no money was lost, but not that calculated columns are right.
 
## Contract assistant (RAG)
 
Answers questions about 20 supplier contracts and shows its source.
 
```mermaid
flowchart LR
    Q[Question] --> V{One vendor named?}
    V -- no --> A[Ask for the vendor]
    V -- yes --> S[Search that vendor's contract<br/>ChromaDB]
    S --> G[Gemini answers from<br/>the top 3 sections]
    G --> R[Answer with source]
```
 
**Search test:** 40 questions, correct section ranked first
 
| Embedding model | No vendor filter | With vendor filter |
|---|---|---|
| all-MiniLM-L6-v2 | 5/40 | 37/40 |
| bge-small-en-v1.5 | 6/40 | 37/40 |
 
The contracts are nearly identical, so filtering by vendor helped far more than changing the model.
 
**Full test:** 50 of 50 correct with `gemini-3.5-flash-lite`
 
| Question type | Correct |
|---|---|
| Answer is in the contract (right number and right source) | 40/40 |
| Answer is not in the contract (says so) | 5/5 |
| No vendor named (asks for one) | 5/5 |
 
Questions and answers are in `eval/`.
 
## Use it from Claude (MCP)
 
`mcp_server.py` gives Claude Desktop two read-only tools:
 
| Tool | Source |
|---|---|
| `get_vendor_spend` | Gold table |
| `search_contracts` | ChromaDB contract search |
 
One question can use both. Here Claude finds the top vendor, then reads that vendor's contract:
 
![Claude answering from both tools](docs/demo.png)
 
I checked this with four questions by hand. The 50-question score above is for the Gemini assistant.
 
### Set it up
 
```bash
pip install -r requirements.txt -r requirements-rag.txt
python -m src.pipeline
python -m src.export_gold data/lakehouse data/gold
python -m src.generate_contracts
python -m src.build_index
python check_mcp.py
```
 
Then add the server to `claude_desktop_config.json`, using full paths:
 
```json
{
  "mcpServers": {
    "invoice-lakehouse": {
      "command": "C:\\path\\to\\.venv\\Scripts\\python.exe",
      "args": ["C:\\path\\to\\invoice-lakehouse-rag\\mcp_server.py"]
    }
  }
}
```
 
## Limitations
 
- The data is synthetic, with errors added on purpose.
- Spark runs on one machine, not a cluster.
- Each run is a full reload, not incremental.
- The contracts are short and share one template, so real contracts would be harder.
- The Gemini assistant needs exactly one vendor ID in each question, such as V001.
 
## Next
 
- Load only new invoices instead of everything.
- Run the pipeline on AWS.
 
