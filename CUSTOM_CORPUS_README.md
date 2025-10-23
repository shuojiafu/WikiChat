# Custom Corpus Adaptation Guide

Welcome! This directory contains everything you need to adapt WikiChat to your own corpus.

## 📚 What's Included

### 1. **GETTING_STARTED_CUSTOM_CORPUS.md** ⭐ START HERE
Complete step-by-step guide with:
- 6 phases from data prep to deployment
- Detailed checklists
- Troubleshooting section
- Time estimates for each phase
- Command reference

**Read this first!**

### 2. **preprocessing/preprocess_custom_corpus_template.py**
Ready-to-use preprocessing scripts for:
- Text files
- PDFs
- JSON/JSONL
- CSV data
- Web scraping
- Database queries

**Pick your data source, customize, and run!**

### 3. **CUSTOM_CORPUS_PROMPT_GUIDE.md**
Guide to customizing prompts:
- What to change vs. what to keep
- Examples for different domains (medical, legal, e-commerce, etc.)
- Testing and iteration tips
- Common patterns

**Essential for good search quality!**

### 4. **CUSTOM_CORPUS_TEMPLATE.py**
Corpus definition templates for:
- Medical research
- Company documentation
- Legal documents
- Product catalogs
- Academic papers

**Copy, customize, add to corpora.py!**

## 🚀 Quick Start (30 minutes)

If you just want to test with sample data:

```bash
# 1. Prepare sample data (create a few .txt files)
mkdir -p data/sample
echo "This is a test document about dogs. Dogs are loyal animals." > data/sample/dogs.txt
echo "This is a test document about cats. Cats are independent animals." > data/sample/cats.txt

# 2. Preprocess
python preprocessing/preprocess_custom_corpus_template.py \
    --mode text_files \
    --input_dir data/sample \
    --output_file data/test_corpus.jsonl

# 3. Start services
inv start-qdrant-and-tei

# 4. Index
inv index-collection \
    --collection-path data/test_corpus.jsonl \
    --collection-name test_corpus

# 5. Add to corpora.py (minimal example)
# Add this at the end of corpora.py before all_corpus_objects:
"""
test_corpus = Corpus(
    name="Test Corpus",
    corpus_id="test_corpus",
    icon_path="/public/img/wikipedia.png",
    llm_corpus_description="A test corpus about animals",
    human_description_markdown="Test corpus for trying WikiChat",
    chat_starters=[
        ChatStarter(
            display_label="Animals",
            chat_message="Tell me about dogs.",
            icon_path="",
        ),
    ],
    overwritten_parameters={
        "engine": "gpt-4o-mini",
        "do_refine": False,
    },
)
"""
# And add test_corpus to all_corpus_objects list

# 6. Start retriever
inv start-retriever --retriever-port 5100

# 7. Test
inv demo --corpus_id test_corpus --engine gpt-4o-mini
```

## 📖 Documentation Overview

### For Different Use Cases

**"I have text files"**
→ Read: GETTING_STARTED (Phase 1, Example 1)
→ Use: preprocess_custom_corpus_template.py --mode text_files

**"I have PDFs"**
→ Read: GETTING_STARTED (Phase 1, Example 2)
→ Use: preprocess_custom_corpus_template.py --mode pdf_files
→ Install: `pip install pdfplumber`

**"I have a database"**
→ Read: GETTING_STARTED (Phase 1, Example 6)
→ Use: preprocess_custom_corpus_template.py --mode database
→ Install: `pip install sqlalchemy [your-db-driver]`

**"I want good search quality"**
→ Read: CUSTOM_CORPUS_PROMPT_GUIDE.md
→ Focus on: query.prompt customization
→ See: Medical/Legal/Academic examples

**"I need to configure parameters"**
→ Read: CUSTOM_CORPUS_TEMPLATE.py
→ Section: "PARAMETER TUNING GUIDE"
→ Choose: Speed/Quality/Cost/Balanced preset

**"I'm getting errors"**
→ Read: GETTING_STARTED → Troubleshooting section
→ Check: Common issues table
→ Verify: Checklist items

## 🎯 Minimum Required Changes

To adapt WikiChat to your corpus, you ONLY need to change:

1. **Data preprocessing** (1 new Python file)
   - Create: `preprocessing/preprocess_my_corpus.py`
   - Output: JSONL with Block format

2. **Prompts** (update 1-2 files)
   - Edit: `pipelines/prompts/query.prompt`
   - Add: 3-5 examples from your domain

3. **Corpus config** (30 lines in corpora.py)
   - Add: Your corpus definition
   - Register: In all_corpus_objects list

That's it! Everything else (80% of the codebase) is reusable as-is.

## 📊 Effort Estimates

| Corpus Type | Time | Main Work |
|-------------|------|-----------|
| Simple text files | 1-2 weeks | Text parsing, prompts |
| PDF documents | 2-3 weeks | PDF extraction, formatting |
| Database/API | 2-3 weeks | Query design, schema mapping |
| Complex documents | 3-4 weeks | Structure parsing, metadata |
| Domain-specific (medical/legal) | 4-6 weeks | Terminology, specialized models |

## 🗂️ File Organization

```
WikiChat/
├── GETTING_STARTED_CUSTOM_CORPUS.md     # Start here! Complete guide
├── CUSTOM_CORPUS_PROMPT_GUIDE.md        # Prompt customization
├── CUSTOM_CORPUS_TEMPLATE.py            # Corpus definition examples
├── CUSTOM_CORPUS_README.md              # This file
│
├── preprocessing/
│   └── preprocess_custom_corpus_template.py  # Data processing templates
│
├── pipelines/prompts/
│   ├── query.prompt                     # Customize this!
│   ├── draft_w_citation.prompt          # Optional: customize
│   └── ...                              # Other prompts (optional)
│
└── corpora.py                           # Add your corpus here
```

## ✅ Success Checklist

Before you start:
- [ ] Read GETTING_STARTED_CUSTOM_CORPUS.md
- [ ] Understand your data format
- [ ] Have LLM API key ready
- [ ] Know your deployment goal (CLI, web, or both)

After preprocessing:
- [ ] JSONL validated with no errors
- [ ] Sample blocks look correct
- [ ] All required fields present

After indexing:
- [ ] Qdrant shows correct point count
- [ ] Test query returns results
- [ ] Retriever server responds

After testing:
- [ ] CLI chatbot works
- [ ] Search queries are relevant
- [ ] Responses are accurate
- [ ] Citations are correct

Ready for production:
- [ ] Web interface tested (if using)
- [ ] Performance is acceptable
- [ ] Monitoring set up
- [ ] Documentation updated

## 🔧 Key Files Reference

### Files You'll Create/Modify

| File | Purpose | Required? |
|------|---------|-----------|
| `preprocessing/preprocess_my_corpus.py` | Convert your data → JSONL | ✅ Yes |
| `corpora.py` | Add corpus definition | ✅ Yes |
| `pipelines/prompts/query.prompt` | Search query examples | ✅ Yes |
| `pipelines/prompts/draft_w_citation.prompt` | Response style | ⚠️ Recommended |
| `public/img/my_icon.png` | Corpus icon | ❌ Optional |

### Files You'll Use (No Changes Needed)

| File | Purpose |
|------|---------|
| `pipelines/chatbot.py` | Dialogue pipeline |
| `retrieval/retriever_server.py` | Search API |
| `retrieval/create_index.py` | Embedding & indexing |
| `command_line_chatbot.py` | CLI interface |
| `backend_server.py` | Web interface |

## 📞 Getting Help

1. **Read the docs**
   - Start with GETTING_STARTED_CUSTOM_CORPUS.md
   - Check relevant guide for your use case
   - Review examples in templates

2. **Check examples**
   - Look at existing corpora in corpora.py
   - See Wikipedia preprocessing as reference
   - Review template code comments

3. **Troubleshoot**
   - Consult Troubleshooting section
   - Verify checklist items
   - Check error messages

4. **Test incrementally**
   - Start with small sample
   - Validate at each step
   - Fix issues before moving on

## 🎓 Learning Path

### Beginner
1. Read GETTING_STARTED (Phase 1-2)
2. Try Quick Start above with sample data
3. Customize for your small dataset
4. Test with CLI

### Intermediate
1. Complete all 6 phases
2. Customize all prompts
3. Tune parameters
4. Deploy web interface

### Advanced
1. Fine-tune embedding models
2. Customize pipeline stages
3. Add evaluation metrics
4. Multi-corpus support

## 📈 What to Expect

### Week 1: Data Preparation
- Understand data format
- Write preprocessing script
- Validate output
- Process sample data

### Week 2: Configuration & Testing
- Customize prompts
- Add corpus definition
- Index data
- Test with CLI

### Week 3-4: Refinement & Deployment
- Iterate on prompts based on testing
- Tune parameters
- Deploy web interface
- Set up monitoring

## 🎉 Success Stories

Common corpus types successfully adapted:
- Medical research papers (PubMed)
- Legal documents (court cases)
- Company documentation (policies, guides)
- Product catalogs (e-commerce)
- News archives (historical newspapers)
- Academic papers (arXiv, conference proceedings)
- Technical documentation (API docs, manuals)

Your corpus can be next!

## 🚦 Next Steps

1. **Read** → GETTING_STARTED_CUSTOM_CORPUS.md
2. **Prepare** → Your data and environment
3. **Process** → Convert data to JSONL
4. **Configure** → Add corpus definition
5. **Test** → Verify everything works
6. **Deploy** → Launch your custom WikiChat!

Questions? Check the troubleshooting sections in each guide.

Good luck! 🚀

---

**Pro Tips:**

💡 Start small - test with 100 documents before processing millions

💡 Validate early - check JSONL format before indexing

💡 Iterate on prompts - they're the key to search quality

💡 Use appropriate models - gpt-4o-mini for testing, gpt-4o for production

💡 Monitor performance - track search quality and response time

💡 Keep backups - save original data and successful configs
