# Customizing Prompts for Your Corpus

This guide explains how to adapt WikiChat prompts for your own corpus. You only need to update **few-shot examples** in the prompts - the structure and instructions remain the same.

## Overview

WikiChat uses several prompts for different stages of the dialogue pipeline. The most important ones to customize are:

1. **query.prompt** - Generates search queries from user questions
2. **draft_w_citation.prompt** - Generates responses with citations
3. **generate_split_claims.prompt** - Extracts claims to verify
4. **filter_irrelevant_info.prompt** - Filters relevant information

## Prompt Structure

Each prompt file follows this format:

```
# instruction
[Main task description for the LLM]

# distillation instruction
[Simplified version for faster/smaller models]

# input
[Example user interaction 1]

# output
[Expected output 1]

# input
[Example user interaction 2]

# output
[Expected output 2]

... more examples ...

# input
Corpus: {{ llm_corpus_description }}
{{ dlg.history(num_turns=1) }}
```

## What to Change

### ✅ DO Change:
- **Few-shot examples** in `# input` and `# output` sections
- **Corpus name** in examples (e.g., "Multilingual Wikipedia" → "Medical Research Database")
- **Domain-specific terminology** and example questions

### ❌ DON'T Change:
- The `# instruction` section (it's corpus-agnostic)
- The final template section with `{{ variables }}`
- The XML-style tags like `<search_query>` or `<response>`

## Step-by-Step: Customizing query.prompt

This is the most important prompt to customize. It determines what gets searched in your corpus.

### 1. Copy the Original

```bash
cp pipelines/prompts/query.prompt pipelines/prompts/query_custom.prompt
```

### 2. Update Examples

Find the examples section (starts around line 22) and replace with your domain:

**Original (Wikipedia example):**
```
# input
Corpus: Multilingual Wikipedia.
User: do you know yoko ono?
Chatbot: Yes, I know who Yoko Ono is...
User: was she related to the beatles?
Chatbot: Yes, she was married to John Lennon of the Beatles.
User: really? why do people hate her so much?

# output
<search_query>
Reasons people dislike Yoko Ono, the wife of John Lennon
</search_query>
```

**Example A: Medical Research Corpus**
```
# input
Corpus: PubMed Medical Research Database containing peer-reviewed medical articles.
User: Tell me about diabetes treatments.
Chatbot: Type 2 diabetes is commonly treated with metformin as first-line therapy...
User: What about newer GLP-1 medications?

# output
<search_query>
GLP-1 agonist medications for type 2 diabetes
efficacy and safety of GLP-1 receptor agonists
</search_query>
```

**Example B: Legal Documents Corpus**
```
# input
Corpus: US Federal Court Decisions and Legal Precedents.
User: What's the precedent for software patents?
Chatbot: Software patents have been controversial since the 1970s...
User: Has there been a recent Supreme Court ruling?

# output
<search_query>
recent Supreme Court decisions on software patents
Alice Corp v. CLS Bank software patent ruling
</search_query>
```

**Example C: Company Documentation**
```
# input
Corpus: Internal company documentation including policies, procedures, and technical guides.
User: How do I request time off?
Chatbot: You can request time off through the HR portal...
User: What if it's for medical leave?

# output
<search_query>
medical leave policy and procedures
FMLA medical leave request process
</search_query>
```

**Example D: E-commerce Product Catalog**
```
# input
Corpus: Product catalog with descriptions, specifications, and reviews.
User: I need a laptop for video editing.
Chatbot: For video editing, you'll want a laptop with a powerful CPU and GPU...
User: What about battery life for portable work?

# output
<search_query>
laptops for video editing with long battery life
portable workstation laptops with good performance
</search_query>
```

### 3. Update Corpus Description

In `corpora.py`, make sure your `llm_corpus_description` matches what you use in examples:

```python
my_corpus = Corpus(
    name="My Medical Database",
    corpus_id="medical_db",
    llm_corpus_description="PubMed Medical Research Database containing peer-reviewed medical articles",
    ...
)
```

## Customizing Other Prompts

### draft_w_citation.prompt

This generates the final response. Update examples to match your domain's citation style and tone.

**Key sections to customize:**
- Example conversations showing your corpus's content style
- Citation format (e.g., academic vs. informal)
- Terminology specific to your domain

### generate_split_claims.prompt

Extracts factual claims from responses. Update to match the types of claims in your domain.

**Example customizations:**
- Medical corpus: focus on treatment claims, dosage information
- Legal corpus: focus on legal precedents, statutory references
- Technical docs: focus on procedures, specifications

### filter_irrelevant_info.prompt

Filters retrieved information. Update examples showing what's relevant vs. irrelevant in your domain.

## Quick Customization Template

Here's a minimal template for creating corpus-specific examples:

```markdown
# input
Corpus: [YOUR CORPUS DESCRIPTION]
User: [Question about topic A]

# output
<search_query>
[Query for topic A]
</search_query>


# input
Corpus: [YOUR CORPUS DESCRIPTION]
User: [Question about topic B]
Chatbot: [Response about topic B]
User: [Follow-up question]

# output
<search_query>
[Query incorporating conversation context]
</search_query>


# input
Corpus: [YOUR CORPUS DESCRIPTION]
User: [Question that doesn't need search]

# output
<search_query>
None
</search_query>
```

## Testing Your Prompts

After customizing prompts:

1. **Test with sample queries:**
```bash
inv demo --corpus_id my_corpus --engine gpt-4o-mini
```

2. **Check if search queries are appropriate:**
   - Are they specific enough?
   - Do they use domain terminology correctly?
   - Do they return relevant results?

3. **Iterate based on results:**
   - Add more examples for query types that don't work well
   - Refine corpus description if queries are off-topic
   - Adjust terminology in examples

## Common Patterns

### Multi-language Support
If your corpus is multilingual, include examples in each language:

```
# input
Corpus: Multilingual Legal Database
User: Quels sont les droits des employés en France?

# output
<search_query>
droits des employés en France
employment rights in France
</search_query>
```

### Temporal Queries
If your corpus has time-sensitive information:

```
# input
Corpus: Financial News Archive
User: What were the market trends in 2023?

# output
<search_query>
stock market trends 2023
financial market performance 2023
</search_query>
```

### Structured Data
If your corpus includes structured information (tables, specs):

```
# input
Corpus: Product Specifications Database
User: Compare memory options for the X200 series.

# output
<search_query>
X200 series memory specifications
X200 RAM configuration options
</search_query>
```

## Checklist

Before deploying your customized prompts:

- [ ] Updated at least 3-5 examples in query.prompt
- [ ] Examples use terminology from your domain
- [ ] Corpus description is clear and specific
- [ ] Examples show both simple and complex queries
- [ ] Included examples of questions that don't need search
- [ ] Tested with real user queries from your domain
- [ ] Verified search queries return relevant results
- [ ] Updated other prompts if needed (draft, claims, filter)

## Troubleshooting

**Problem:** Search queries are too generic
- **Solution:** Add more specific examples with domain terminology

**Problem:** Irrelevant results returned
- **Solution:** Make llm_corpus_description more specific

**Problem:** Wrong language used in queries
- **Solution:** Add multilingual examples if applicable

**Problem:** Queries miss important context
- **Solution:** Add examples showing conversation context usage

## Advanced: Domain-Specific Instructions

If you need domain-specific behavior, you can add to the instruction section (use sparingly):

```
# instruction
You are an AI assistant designed to provide helpful information to users.
You have access to a medical research database.

[ADDED] When searching medical information:
- Prioritize recent peer-reviewed studies
- Include alternative terminology (e.g., "myocardial infarction" and "heart attack")
- Consider dosage and safety information

...rest of instruction...
```

## Need Help?

- Check existing prompts in `pipelines/prompts/` for patterns
- Look at how different corpora (Wikipedia, African Times) customize examples
- Test iteratively with `inv demo` command
- Monitor retrieval quality and adjust examples accordingly
