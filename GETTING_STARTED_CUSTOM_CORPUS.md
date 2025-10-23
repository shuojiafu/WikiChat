# Getting Started: Adapting WikiChat to Your Own Corpus

This guide walks you through the complete process of adapting WikiChat to work with your own corpus. Follow these steps in order.

## Quick Overview

**What you'll do:**
1. Preprocess your documents → JSONL format
2. Customize prompts with domain examples
3. Add corpus definition to `corpora.py`
4. Index your data
5. Test and deploy

**Time estimate:** 1-4 weeks depending on corpus complexity

## Prerequisites

### System Requirements
- Python 3.11+
- 8GB+ RAM (16GB+ recommended)
- 20GB+ disk space for data and models
- GPU optional but recommended for faster indexing

### Installed Tools
```bash
# Verify pixi is installed
pixi --version

# If not, install from: https://pixi.sh

# Install project dependencies
pixi install
```

### Access Requirements
- LLM API key (OpenAI, Anthropic, etc.)
- Your source documents/data

---

## Phase 1: Data Preprocessing (Days 1-3)

### Step 1: Understand Your Data

First, answer these questions:

1. **What format is your data?**
   - [ ] Text files (.txt, .md)
   - [ ] PDFs
   - [ ] JSON/JSONL
   - [ ] CSV/Excel
   - [ ] Database (SQL)
   - [ ] Web pages
   - [ ] Other: ___________

2. **How should documents be chunked?**
   - [ ] By paragraph
   - [ ] By section/heading
   - [ ] By page (for PDFs)
   - [ ] Fixed size (e.g., 500 tokens)
   - [ ] Custom logic

3. **What metadata do you have?**
   - [ ] Document title
   - [ ] Section/chapter structure
   - [ ] Publication date
   - [ ] URL/source
   - [ ] Category/tags
   - [ ] Author
   - [ ] Other: ___________

### Step 2: Create Preprocessing Script

Choose the appropriate template from `preprocessing/preprocess_custom_corpus_template.py`:

```bash
# Copy the template
cp preprocessing/preprocess_custom_corpus_template.py preprocessing/preprocess_my_corpus.py

# Edit to keep only the mode you need (remove others for clarity)
# Options: text_files, pdf_files, json_data, csv_data, web_scraping, database
```

**Customize your script:**

1. Update document_title extraction logic
2. Define section_title strategy
3. Ensure content is clean and readable
4. Add relevant metadata to block_metadata

**Example for text files:**
```python
def preprocess_text_files(input_dir: str, output_file: str, language: str = "en"):
    blocks = []
    text_files = list(Path(input_dir).glob("**/*.txt"))

    for file_path in tqdm(text_files):
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # CUSTOMIZE: Extract document title
        document_title = file_path.stem.replace("_", " ").title()

        # CUSTOMIZE: Split content (by paragraph, section, etc.)
        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]

        for i, paragraph in enumerate(paragraphs):
            if len(paragraph) < 50:  # Skip short paragraphs
                continue

            block = Block(
                document_title=document_title,
                section_title=f"Section {i+1}",  # CUSTOMIZE as needed
                content=paragraph,
                url=f"file://{file_path.absolute()}",
                last_edit_date=datetime.fromtimestamp(file_path.stat().st_mtime),
                block_metadata={
                    "language": language,
                    "type": BlockType.TEXT,
                }
            )
            blocks.append(block)

    save_blocks_to_jsonl(blocks, output_file)
```

### Step 3: Run Preprocessing

```bash
# Test on a small sample first
python preprocessing/preprocess_my_corpus.py \
    --mode text_files \
    --input_dir data/sample/ \
    --output_file data/my_corpus_sample.jsonl \
    --language en

# Verify output
head -n 3 data/my_corpus_sample.jsonl | python -m json.tool

# If looks good, process full dataset
python preprocessing/preprocess_my_corpus.py \
    --mode text_files \
    --input_dir data/full/ \
    --output_file data/my_corpus.jsonl \
    --language en
```

### Step 4: Validate Output

Check that your JSONL is valid:

```bash
# Count blocks
wc -l data/my_corpus.jsonl

# Validate JSON format
python -c "
import json
with open('data/my_corpus.jsonl', 'r') as f:
    for i, line in enumerate(f, 1):
        try:
            json.loads(line)
        except json.JSONDecodeError as e:
            print(f'Error on line {i}: {e}')
            break
    else:
        print(f'✓ All {i} lines are valid JSON')
"

# Check required fields
python -c "
import json
required = ['document_title', 'section_title', 'content']
with open('data/my_corpus.jsonl', 'r') as f:
    line = f.readline()
    block = json.loads(line)
    missing = [f for f in required if f not in block]
    if missing:
        print(f'✗ Missing required fields: {missing}')
    else:
        print(f'✓ All required fields present')
        print(f'  Sample: {block[\"document_title\"][:50]}...')
"
```

**Common issues and fixes:**

| Issue | Fix |
|-------|-----|
| Empty content | Add validation: `if len(content) < 10: continue` |
| Very long blocks | Split large blocks (>2000 tokens) |
| Missing titles | Use filename or first line as title |
| Special characters | Ensure UTF-8 encoding: `open(..., encoding='utf-8')` |
| JSON errors | Escape quotes in content: `json.dumps(...)` |

---

## Phase 2: Prompt Customization (Days 4-5)

### Step 5: Understand Prompt Structure

WikiChat uses few-shot prompts. You only need to update **examples**, not instructions.

Key prompts to customize:
1. `query.prompt` - Most important! Controls search queries
2. `draft_w_citation.prompt` - Response generation style
3. `generate_split_claims.prompt` - Claim extraction (optional)
4. `filter_irrelevant_info.prompt` - Information filtering (optional)

### Step 6: Customize query.prompt

This is the most critical prompt - it determines search quality.

```bash
# Read the guide first
cat CUSTOM_CORPUS_PROMPT_GUIDE.md

# Copy original prompt
cp pipelines/prompts/query.prompt pipelines/prompts/query_backup.prompt
```

**Edit `pipelines/prompts/query.prompt`:**

Find the examples section (around line 23) and replace Wikipedia examples:

**Before:**
```
# input
Corpus: Multilingual Wikipedia.
User: do you know yoko ono?
...
```

**After (example for medical corpus):**
```
# input
Corpus: PubMed Medical Research Database containing peer-reviewed medical articles.
User: Tell me about diabetes treatments.
Chatbot: Type 2 diabetes is commonly treated with metformin...
User: What about newer GLP-1 medications?

# output
<search_query>
GLP-1 agonist medications for type 2 diabetes
efficacy and safety of GLP-1 receptor agonists
</search_query>
```

**Guidelines:**
- Include 3-5 examples from your domain
- Show both simple and complex queries
- Include conversation context examples
- Use domain-specific terminology
- Include an example of "None" (no search needed)

### Step 7: Test Prompts

Before full deployment, test that prompts work:

```bash
# We'll test in Phase 3 after indexing
# For now, ensure examples match your corpus content
```

---

## Phase 3: Corpus Configuration (Day 6)

### Step 8: Define Your Corpus

Open `CUSTOM_CORPUS_TEMPLATE.py` and choose a template that matches your use case.

Copy the appropriate template to `corpora.py`:

```bash
# View examples in the template
cat CUSTOM_CORPUS_TEMPLATE.py

# Edit corpora.py to add your corpus
# (Use your editor of choice)
```

**Add to `corpora.py`** (at the end, before `all_corpus_objects`):

```python
my_medical_db = Corpus(
    name="Medical Research Database",
    corpus_id="medical_db_2024",  # MUST MATCH indexing collection name
    icon_path="/public/img/medical_icon.png",
    llm_corpus_description="PubMed medical research database containing peer-reviewed abstracts from biomedical journals",
    human_description_markdown="""
    A comprehensive database of medical research abstracts.

    **Coverage:**
    - Over 30 million articles
    - Updated weekly
    - All major medical specialties
    """,
    chat_starters=[
        ChatStarter(
            display_label="Diabetes",
            chat_message="What are the latest treatments for Type 2 diabetes?",
            icon_path="https://example.com/diabetes.png",
        ),
        ChatStarter(
            display_label="Cancer",
            chat_message="Tell me about immunotherapy for cancer.",
            icon_path="https://example.com/cancer.png",
        ),
    ],
    overwritten_parameters={
        "engine": "gpt-4o-mini",
        "do_refine": False,
        "do_reranking": True,
    },
)
```

**Then add to the list at the bottom of `corpora.py`:**

```python
all_corpus_objects = [
    wikipedia_corpus,
    the_african_times_corpus,
    general_history_of_africa_corpus,
    my_medical_db,  # ADD YOUR CORPUS HERE
]
```

### Step 9: Add Icon (Optional)

```bash
# Create public/img if it doesn't exist
mkdir -p public/img

# Add your icon (512x512 PNG recommended)
# Place at: public/img/my_corpus_icon.png

# Or use a URL in corpus definition:
# icon_path="https://example.com/icon.png"
```

---

## Phase 4: Indexing (Days 7-8)

### Step 10: Start Docker Services

WikiChat needs Qdrant (vector database) and TEI (embedding server):

```bash
# Start Qdrant + TEI containers
inv start-qdrant-and-tei

# Verify they're running
docker ps

# You should see:
# - qdrant/qdrant
# - ghcr.io/huggingface/text-embeddings-inference
```

**Troubleshooting Docker:**
```bash
# If ports are in use
inv stop-qdrant-and-tei

# Check logs
docker logs qdrant
docker logs tei

# Restart if needed
docker restart qdrant tei
```

### Step 11: Create Index

This embeds your documents and stores them in Qdrant.

```bash
# Index your collection
inv index-collection \
    --collection-path data/my_corpus.jsonl \
    --collection-name medical_db_2024  # MUST MATCH corpus_id in corpora.py

# This will:
# 1. Load JSONL file
# 2. Generate embeddings for each block
# 3. Store in Qdrant vector database
# 4. Create metadata indexes

# Time estimate:
# - 1,000 blocks: ~5 minutes
# - 10,000 blocks: ~30 minutes
# - 100,000 blocks: ~3-5 hours
# - 1,000,000 blocks: ~24-48 hours
```

**Monitor progress:**
```bash
# Watch indexing in another terminal
watch -n 1 'docker logs tei --tail 20'

# Check Qdrant status
curl http://localhost:6333/collections/medical_db_2024
```

**Common indexing issues:**

| Issue | Solution |
|-------|----------|
| Out of memory | Reduce batch size in tasks/defaults.py |
| Slow embedding | Use GPU, or wait longer |
| Collection exists | Delete first: `curl -X DELETE http://localhost:6333/collections/medical_db_2024` |
| TEI not responding | Restart: `docker restart tei` |

### Step 12: Verify Index

```bash
# Check collection info
curl http://localhost:6333/collections/medical_db_2024 | python -m json.tool

# Should show:
# - points_count: [number of blocks]
# - status: green

# Test search
curl -X POST http://localhost:6333/collections/medical_db_2024/points/search \
    -H "Content-Type: application/json" \
    -d '{
        "vector": [0.1, 0.2, ...],  # Would need real embedding
        "limit": 5
    }'
```

---

## Phase 5: Testing (Days 9-10)

### Step 13: Start Retriever Server

```bash
# Start the retriever API server
inv start-retriever --retriever-port 5100

# In another terminal, verify it's running
curl http://localhost:5100/health

# Test retrieval (optional)
curl -X POST http://localhost:5100/medical_db_2024/search \
    -H "Content-Type: application/json" \
    -d '{
        "queries": ["diabetes treatment"],
        "num_blocks": 5
    }' | python -m json.tool
```

### Step 14: Test with CLI

```bash
# Test your corpus with command-line chatbot
inv demo \
    --corpus_id medical_db_2024 \
    --engine gpt-4o-mini \
    --retriever_endpoint http://localhost:5100/medical_db_2024

# Try these test queries:
# 1. Ask a domain-specific question
# 2. Ask a follow-up question
# 3. Ask something not in your corpus
# 4. Ask in a different language (if multilingual)
```

**What to look for:**
- [ ] Search queries are relevant to your domain
- [ ] Retrieved blocks contain useful information
- [ ] Response is well-formatted with citations
- [ ] Citations link to correct sources
- [ ] Handles questions outside corpus gracefully

### Step 15: Iterate on Prompts

Based on testing, refine your prompts:

```bash
# If search queries are too generic:
# → Add more specific examples to query.prompt

# If responses miss key information:
# → Increase query_post_reranking_num in corpora.py
# → Enable do_reranking if disabled

# If responses are too slow:
# → Disable do_refine
# → Reduce query_pre_reranking_num

# If citations are poor:
# → Update draft_w_citation.prompt examples
```

**Iteration cycle:**
1. Edit prompts or config
2. Restart: `inv demo --corpus_id ...`
3. Test again
4. Repeat until satisfied

---

## Phase 6: Deployment (Days 11-14)

### Step 16: Web Interface (Optional)

Deploy the Chainlit web UI for a better user experience:

```bash
# Configure API keys
export OPENAI_API_KEY="sk-..."
# or create .env file

# Start web interface
inv chainlit

# Open browser to http://localhost:8000

# Your corpus will appear in chat profiles dropdown
```

**Customize web UI (optional):**
```bash
# Edit backend_server.py to customize:
# - Branding
# - Chat settings
# - Authentication
# - Logging
```

### Step 17: Production Setup

For production deployment:

**1. Set up environment:**
```bash
# Use environment variables for API keys
export OPENAI_API_KEY="..."
export ANTHROPIC_API_KEY="..."

# Or use .env file
cp .env.example .env
# Edit .env with your keys
```

**2. Configure database (optional):**
```bash
# For conversation history, configure database.py
# Default uses Cosmos DB, can adapt to PostgreSQL, etc.
```

**3. Set up monitoring:**
```bash
# Monitor retriever
curl http://localhost:5100/health

# Monitor Qdrant
curl http://localhost:6333/metrics
```

**4. Scale for production:**
```yaml
# docker-compose.yml (example)
version: '3'
services:
  qdrant:
    image: qdrant/qdrant
    ports:
      - "6333:6333"
    volumes:
      - ./qdrant_data:/qdrant/storage

  retriever:
    build: .
    command: inv start-retriever
    ports:
      - "5100:5100"
    depends_on:
      - qdrant

  chainlit:
    build: .
    command: inv chainlit
    ports:
      - "8000:8000"
    depends_on:
      - retriever
```

### Step 18: Performance Tuning

Optimize for your use case:

**For speed:**
```python
overwritten_parameters={
    "engine": "gpt-4o-mini",
    "do_refine": False,
    "do_reranking": True,
    "query_pre_reranking_num": 10,
    "query_post_reranking_num": 2,
}
```

**For quality:**
```python
overwritten_parameters={
    "engine": "gpt-4o",
    "do_refine": True,
    "do_reranking": True,
    "query_pre_reranking_num": 30,
    "query_post_reranking_num": 5,
}
```

**For cost:**
```python
overwritten_parameters={
    "engine": "gpt-4o-mini",
    "do_refine": False,
    "do_reranking": False,
    "query_pre_reranking_num": 10,
}
```

---

## Checklist: Is Your Corpus Ready?

### Data Preparation
- [ ] Preprocessing script creates valid JSONL
- [ ] All blocks have required fields (document_title, section_title, content)
- [ ] Content is clean and well-formatted
- [ ] Metadata is complete and accurate
- [ ] Tested on sample data first

### Prompts
- [ ] Updated query.prompt with 3-5 domain examples
- [ ] Examples use domain-specific terminology
- [ ] Corpus description is clear and specific
- [ ] Tested that search queries are relevant

### Configuration
- [ ] Added corpus definition to corpora.py
- [ ] corpus_id matches indexed collection name
- [ ] Icon added (or URL specified)
- [ ] Chat starters are relevant and helpful
- [ ] Parameters tuned for use case

### Indexing
- [ ] Docker services running (Qdrant + TEI)
- [ ] Collection indexed successfully
- [ ] Verified collection in Qdrant
- [ ] Retriever server running

### Testing
- [ ] CLI chatbot works with test queries
- [ ] Search retrieves relevant information
- [ ] Responses are accurate and well-cited
- [ ] Citations link correctly
- [ ] Handles edge cases gracefully

### Deployment
- [ ] API keys configured
- [ ] Web interface tested (if using)
- [ ] Database configured (if using)
- [ ] Monitoring set up
- [ ] Performance acceptable

---

## Quick Reference: Common Commands

```bash
# Preprocessing
python preprocessing/preprocess_my_corpus.py \
    --mode text_files \
    --input_dir data/input/ \
    --output_file data/output.jsonl

# Start services
inv start-qdrant-and-tei

# Index data
inv index-collection \
    --collection-path data/output.jsonl \
    --collection-name my_corpus_id

# Start retriever
inv start-retriever --retriever-port 5100

# Test CLI
inv demo --corpus_id my_corpus_id --engine gpt-4o-mini

# Start web UI
inv chainlit

# Stop services
inv stop-qdrant-and-tei
```

---

## Troubleshooting

### Issue: Indexing fails with "Out of memory"

**Solution:**
```python
# Edit tasks/defaults.py
EMBED_BATCH_SIZE = 32  # Reduce from default 64
```

### Issue: Search returns irrelevant results

**Solutions:**
1. Add more specific examples to query.prompt
2. Make llm_corpus_description more detailed
3. Enable reranking: `"do_reranking": True`
4. Increase reranking: `"query_pre_reranking_num": 30`

### Issue: Responses are slow

**Solutions:**
1. Use faster model: `"engine": "gpt-4o-mini"`
2. Disable refinement: `"do_refine": False`
3. Reduce results: `"query_post_reranking_num": 2`

### Issue: Docker containers won't start

**Solutions:**
```bash
# Check if ports are in use
lsof -i :6333  # Qdrant
lsof -i :8080  # TEI

# Kill processes on those ports if needed
kill -9 [PID]

# Restart containers
inv stop-qdrant-and-tei
inv start-qdrant-and-tei
```

### Issue: Citations are incorrect

**Solutions:**
1. Verify URLs in preprocessed data are correct
2. Check block.url field in JSONL
3. Update draft_w_citation.prompt examples

### Issue: Corpus doesn't appear in web UI

**Solutions:**
1. Verify corpus added to `all_corpus_objects` list
2. Restart Chainlit: `Ctrl+C` then `inv chainlit`
3. Check for Python syntax errors: `python -c "import corpora"`

---

## Getting Help

- **Documentation:** Check README.md and code comments
- **Examples:** Look at existing corpora in corpora.py
- **Templates:** Use provided templates in this directory
- **Issues:** Check GitHub issues or documentation

---

## Next Steps

After successfully deploying your corpus:

1. **Monitor usage and quality**
   - Track which queries work well
   - Identify gaps in coverage
   - Collect user feedback

2. **Iterate and improve**
   - Add more examples to prompts
   - Tune parameters based on usage
   - Update corpus as new content is available

3. **Scale up**
   - Add more corpora
   - Deploy to production infrastructure
   - Set up automated updates

4. **Advanced customization**
   - Fine-tune embedding models
   - Customize pipeline stages
   - Add domain-specific features

Good luck! 🚀
