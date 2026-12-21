# AskDan.Embedder

The embedding server and vector store for [Ask Dan](https://github.com/Dan-Primus/ask-dan). It turns text into embeddings with a model that runs on your own machine, stores them in ChromaDB, and includes a small web UI for browsing what has been stored.

[AskDan.Ingestor](https://github.com/Dan-Primus/AskDan.Ingestor) is its main client, but anything that can send HTTP requests can use it.

| Part | Folder | Stack |
|---|---|---|
| Embedding API | `embed_server/` | Python, FastAPI, sentence-transformers, ChromaDB |
| Admin UI | `askdan-admin/` | React, TypeScript, Tailwind CSS, TanStack Query |

## Quick start

You need Python 3.10 or later. The setup below was checked with Python 3.13 on Windows.

**1. Clone and create a virtual environment**

```bash
git clone https://github.com/Dan-Primus/AskDan.Embedder.git
cd AskDan.Embedder
python -m venv venv
```

Activate it with `venv\Scripts\Activate.ps1` in PowerShell, or `source venv/bin/activate` on macOS and Linux.

**2. Install the dependencies**

```bash
pip install fastapi uvicorn chromadb sentence-transformers transformers
```

There is no `requirements.txt` yet, and `pyproject.toml` does not list these packages. The install includes PyTorch, so it is a large download.

**3. Start the server** from the repository root

```bash
python -m uvicorn embed_server.main:app --port 8001
```

The first start downloads the `all-MiniLM-L6-v2` model from Hugging Face.

**4. Check it**

```bash
curl http://localhost:8001/ping
```

This returns `{"status":"ok"}`. Interactive API docs are at <http://localhost:8001/docs>.

VS Code users can start the server with the included **Run FastAPI App** launch configuration.

## API

| Method and path | Description |
|---|---|
| `GET /ping` | Health check |
| `GET /stats` | Collection name and number of stored chunks |
| `POST /embed` | Embeds one text, and stores it if an `id` is given |
| `POST /add_documents` | Embeds and stores several documents |
| `POST /count_tokens` | Counts tokens with the model's own tokenizer |
| `GET /chunks` | Lists stored chunks with filters and paging |
| `GET /debug/chunks/raw` | Returns every stored chunk, without paging |

### Embed a text

```http
POST /embed
Content-Type: application/json

{
  "text": "public class CustomerService { ... }",
  "id": "CustomerService_CustomerService",
  "metadata": { "File": "CustomerService.cs", "ChunkType": "class", "Name": "CustomerService" }
}
```

The response is `{"embedding": [ ... ]}`, with 384 numbers. Leave out `id` to get an embedding without storing anything. If you do send an `id`, also send at least one metadata entry, because ChromaDB rejects empty metadata.

### Add several documents

```http
POST /add_documents
Content-Type: application/json

{
  "documents": [
    {
      "id": "doc-001",
      "text": "public class MyService { ... }",
      "metadata": { "file": "MyService.cs", "type": "class" }
    }
  ]
}
```

The response is `{"status": "success", "added": 1}`. Here, metadata values must be strings. There is a ready-made example in [`samples/sample_payload.json`](samples/sample_payload.json).

### Count tokens

`POST /count_tokens` with `{"text": "The quick brown fox"}` returns `{"tokens": 4}`.

### List chunks

`GET /chunks?q=customer&limit=10&offset=0`

| Parameter | Matches | Default |
|---|---|---|
| `q` | Text anywhere in the chunk, ignoring case | |
| `file` | Exact value of the `file` metadata key | |
| `type` | Exact value of the `type` metadata key | |
| `Name` | Exact value of the `Name` metadata key | |
| `limit` | Page size | `100` |
| `offset` | Chunks to skip | `0` |

The response contains `chunks`, `total`, `hasNext`, `limit` and `offset`. This is a plain text match, not a semantic search. There is no semantic search endpoint yet.

## Admin UI

With the server running, open a second terminal in the repository root. You need Node.js (checked with version 20).

```bash
cd askdan-admin
npm install
npm start
```

Open <http://localhost:3000>. You can search and filter chunks, page through them ten at a time, and select one to see its full text and metadata.

The UI expects the API at `http://localhost:8001` (set in `src/api/chunks.ts`), and the API accepts browser requests only from `http://localhost:3000` (set in `embed_server/main.py`). If you change either port, update both files.

## Configuration

These values are set in `embed_server/main.py`:

| Setting | Value |
|---|---|
| Embedding model | `all-MiniLM-L6-v2` (384 dimensions) |
| ChromaDB collection | `askdan` |
| Data folder | `chroma_store/`, relative to where you start the server |
| Log file | `askdan.log`, relative to where you start the server |

The repository includes a `chroma_store/` with sample data from development. To begin with an empty index, stop the server and delete that folder. **This permanently removes everything stored in it.**

## Tests

```bash
pip install pytest pytest-asyncio httpx
python -m pytest
```

The tests load the real model and use the `chroma_store/` in the current folder, so they add a `test_id_123` entry to it.

`npm test` in `askdan-admin` currently fails. It still contains the Create React App sample test, and Jest cannot load `axios` with the current setup.

## Project layout

```text
embed_server/
├── main.py            API routes, model and ChromaDB setup
└── schemas.py         Request types for /add_documents
askdan-admin/src/
├── pages/             Chunk browser page
├── components/        Chunk card and detail drawer
├── hooks/             Data fetching hook
└── api/               API client
samples/               Example request body
tests/                 API tests
chroma_store/          ChromaDB data
```

## Troubleshooting

### `UnicodeEncodeError` at startup on Windows

This happens when the server's output is redirected to a file, because it prints emoji. Set `PYTHONUTF8=1` before starting it. In PowerShell:

```powershell
$env:PYTHONUTF8 = "1"
```

## Known limitations

- **Existing IDs are not updated.** Sending new text with an ID that is already stored returns success but keeps the old text.
- **The file and type filters miss the Ingestor's chunks.** They look for `file` and `type`, while the Ingestor writes `File` and `ChunkType`. Text search and the `Name` filter work for both.
- **Long text is cut off when embedded.** The model reads the first 256 tokens. The full text is stored, but anything after that does not affect the embedding.
- **Listing loads everything.** `/chunks` reads the whole collection for each request, so it will slow down as the collection grows.

## Security

The API has no authentication. The command above makes it available only on your own machine, so avoid exposing it to a network. `chroma_store/` holds the original text of everything indexed, so do not commit it if it contains private code.

## Related repositories

- [ask-dan](https://github.com/Dan-Primus/ask-dan): project overview and architecture
- [AskDan.Ingestor](https://github.com/Dan-Primus/AskDan.Ingestor): reads solutions and sends chunks to this server
