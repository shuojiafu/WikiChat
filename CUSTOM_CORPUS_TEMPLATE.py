"""
Template for adding your custom corpus to WikiChat.

This file shows how to define a new corpus in corpora.py.
Copy the template below and customize it for your needs.

REQUIRED STEPS:
1. Copy this template
2. Customize all fields marked with [CUSTOMIZE]
3. Add to corpora.py
4. Add to all_corpus_objects list at the bottom of corpora.py
"""

from corpora import Corpus, ChatStarter

# ==============================================================================
# TEMPLATE: Basic Corpus Definition
# ==============================================================================

my_custom_corpus = Corpus(
    # [CUSTOMIZE] Display name shown in UI
    name="My Custom Corpus",

    # [CUSTOMIZE] Unique identifier matching your indexed collection name
    # This MUST match the collection name used when running:
    # inv index-collection --collection-name YOUR_CORPUS_ID
    corpus_id="my_custom_corpus",

    # [CUSTOMIZE] Path to icon image (place in public/img/)
    # Can use local path or URL
    icon_path="/public/img/my_corpus_icon.png",

    # [CUSTOMIZE] Short description used in LLM prompts
    # This appears in query.prompt and helps the LLM understand your corpus
    # Be specific about content type, time period, domain, etc.
    llm_corpus_description="A collection of [description for LLM context]",

    # [CUSTOMIZE] Detailed markdown description shown to users
    # Can include links, formatting, lists, etc.
    human_description_markdown="""
    This corpus contains [detailed description for users].

    **Key Features:**
    - Feature 1
    - Feature 2
    - Feature 3

    **Coverage:**
    - Topic area 1
    - Topic area 2
    """,

    # [CUSTOMIZE] Example questions to help users get started
    # These appear as clickable suggestions in the UI
    chat_starters=[
        ChatStarter(
            display_label="Topic 1",
            chat_message="What is [specific question about topic 1]?",
            icon_path="https://example.com/icon1.png",  # Optional icon for this starter
        ),
        ChatStarter(
            display_label="Topic 2",
            chat_message="Tell me about [topic 2].",
            icon_path="https://example.com/icon2.png",
        ),
    ],

    # [CUSTOMIZE] Override default pipeline parameters
    # These customize behavior for your specific corpus
    overwritten_parameters={
        # LLM model to use (options: gpt-4o, gpt-4o-mini, claude-3-5-sonnet, etc.)
        "engine": "gpt-4o-mini",

        # Whether to run refinement stage (improves quality but costs more)
        "do_refine": False,

        # Whether to rerank search results with LLM (improves accuracy but slower)
        "do_reranking": True,

        # Number of results before reranking
        "query_pre_reranking_num": 20,

        # Number of results after reranking to use
        "query_post_reranking_num": 3,

        # Retriever endpoint (if different from default)
        # "retriever_endpoint": "http://localhost:5100/my_custom_corpus",
    },
)


# ==============================================================================
# EXAMPLE 1: Medical Research Corpus
# ==============================================================================

medical_corpus_example = Corpus(
    name="Medical Research Database",
    corpus_id="pubmed_abstracts",
    icon_path="/public/img/medical_icon.png",
    llm_corpus_description="PubMed medical research database containing peer-reviewed abstracts from biomedical journals",
    human_description_markdown="""
    A comprehensive database of medical research abstracts from PubMed.

    **Content:**
    - Peer-reviewed journal articles
    - Clinical trial results
    - Medical research findings
    - Treatment guidelines

    **Coverage:**
    - Over 30 million articles
    - Updated weekly
    - Covers all major medical specialties
    """,
    chat_starters=[
        ChatStarter(
            display_label="Diabetes Treatment",
            chat_message="What are the latest treatments for Type 2 diabetes?",
            icon_path="https://example.com/diabetes.png",
        ),
        ChatStarter(
            display_label="Cancer Research",
            chat_message="Tell me about recent advances in immunotherapy for cancer.",
            icon_path="https://example.com/cancer.png",
        ),
        ChatStarter(
            display_label="Drug Interactions",
            chat_message="What are common drug interactions with statins?",
            icon_path="https://example.com/drugs.png",
        ),
    ],
    overwritten_parameters={
        "engine": "gpt-4o",  # Use more powerful model for medical accuracy
        "do_refine": True,   # Enable refinement for better quality
        "do_reranking": True,
        "query_pre_reranking_num": 30,  # More results for medical queries
        "query_post_reranking_num": 5,
    },
)


# ==============================================================================
# EXAMPLE 2: Company Documentation
# ==============================================================================

company_docs_example = Corpus(
    name="Company Knowledge Base",
    corpus_id="company_docs",
    icon_path="/public/img/company_logo.png",
    llm_corpus_description="Internal company documentation including policies, procedures, technical guides, and FAQ",
    human_description_markdown="""
    Internal knowledge base for employees.

    **Includes:**
    - HR policies and procedures
    - IT documentation
    - Product guides
    - Company policies
    - Technical specifications
    """,
    chat_starters=[
        ChatStarter(
            display_label="Time Off",
            chat_message="How do I request vacation time?",
            icon_path="/public/img/calendar.png",
        ),
        ChatStarter(
            display_label="IT Support",
            chat_message="How do I reset my password?",
            icon_path="/public/img/it.png",
        ),
        ChatStarter(
            display_label="Benefits",
            chat_message="What are the health insurance options?",
            icon_path="/public/img/benefits.png",
        ),
    ],
    overwritten_parameters={
        "engine": "gpt-4o-mini",  # Cost-effective for internal docs
        "do_refine": False,
        "do_reranking": True,
        "query_pre_reranking_num": 15,
        "query_post_reranking_num": 3,
    },
)


# ==============================================================================
# EXAMPLE 3: Legal Documents
# ==============================================================================

legal_corpus_example = Corpus(
    name="US Federal Court Decisions",
    corpus_id="federal_court_cases",
    icon_path="/public/img/legal.png",
    llm_corpus_description="US Federal court decisions and legal precedents from 1950 to present",
    human_description_markdown="""
    Comprehensive database of US Federal court decisions.

    **Coverage:**
    - Supreme Court decisions (1950-present)
    - Federal Circuit Court decisions
    - Legal precedents and citations
    - Case summaries and analyses

    **Search by:**
    - Case name
    - Legal issue
    - Citation
    - Date range
    """,
    chat_starters=[
        ChatStarter(
            display_label="Patent Law",
            chat_message="What are recent precedents in software patent cases?",
            icon_path="https://example.com/patent.png",
        ),
        ChatStarter(
            display_label="First Amendment",
            chat_message="How have courts interpreted free speech online?",
            icon_path="https://example.com/constitution.png",
        ),
    ],
    overwritten_parameters={
        "engine": "gpt-4o",  # Accuracy important for legal
        "do_refine": True,
        "do_reranking": True,
        "query_pre_reranking_num": 25,
        "query_post_reranking_num": 5,
    },
)


# ==============================================================================
# EXAMPLE 4: Product Catalog
# ==============================================================================

product_catalog_example = Corpus(
    name="Product Catalog",
    corpus_id="product_catalog_2024",
    icon_path="/public/img/products.png",
    llm_corpus_description="E-commerce product catalog with specifications, reviews, and pricing",
    human_description_markdown="""
    Comprehensive product catalog for customer support and sales.

    **Includes:**
    - Product specifications
    - Pricing and availability
    - Customer reviews
    - Comparison guides
    - Setup instructions
    """,
    chat_starters=[
        ChatStarter(
            display_label="Laptops",
            chat_message="I need a laptop for video editing. What do you recommend?",
            icon_path="https://example.com/laptop.png",
        ),
        ChatStarter(
            display_label="Compare Products",
            chat_message="Compare the X200 and X300 models.",
            icon_path="https://example.com/compare.png",
        ),
    ],
    overwritten_parameters={
        "engine": "gpt-4o-mini",
        "do_refine": False,
        "do_reranking": True,
        "query_pre_reranking_num": 20,
        "query_post_reranking_num": 5,  # More results for comparison
    },
)


# ==============================================================================
# EXAMPLE 5: Academic Papers
# ==============================================================================

academic_papers_example = Corpus(
    name="Computer Science Papers",
    corpus_id="cs_papers_arxiv",
    icon_path="/public/img/academic.png",
    llm_corpus_description="Computer science research papers from arXiv covering machine learning, systems, and theory",
    human_description_markdown="""
    Collection of computer science research papers from arXiv.

    **Focus Areas:**
    - Machine Learning (cs.LG)
    - Computer Vision (cs.CV)
    - Natural Language Processing (cs.CL)
    - Systems (cs.DC, cs.OS)
    - Theory (cs.DS, cs.CC)

    **Time Period:** 2010-2024
    """,
    chat_starters=[
        ChatStarter(
            display_label="Transformers",
            chat_message="Explain the architecture of transformer models.",
            icon_path="https://example.com/ml.png",
        ),
        ChatStarter(
            display_label="Recent Papers",
            chat_message="What are recent advances in vision-language models?",
            icon_path="https://example.com/papers.png",
        ),
    ],
    overwritten_parameters={
        "engine": "gpt-4o",
        "do_refine": True,
        "do_reranking": True,
        "query_pre_reranking_num": 30,
        "query_post_reranking_num": 5,
    },
)


# ==============================================================================
# HOW TO ADD YOUR CORPUS TO WIKICHAT
# ==============================================================================

"""
STEP 1: Define your corpus above (copy and customize a template)

STEP 2: Add to corpora.py

    Open corpora.py and add your corpus definition after the existing ones:

    # At the end of corpora.py, before all_corpus_objects list:
    my_custom_corpus = Corpus(
        name="...",
        corpus_id="...",
        ...
    )

STEP 3: Add to all_corpus_objects list

    Find the all_corpus_objects list at the bottom of corpora.py:

    all_corpus_objects = [
        wikipedia_corpus,
        the_african_times_corpus,
        general_history_of_africa_corpus,
        my_custom_corpus,  # ADD YOUR CORPUS HERE
    ]

STEP 4: Index your data

    inv index-collection \\
        --collection-path data/my_corpus.jsonl \\
        --collection-name my_custom_corpus  # MUST MATCH corpus_id

STEP 5: Start retriever

    inv start-retriever --retriever-port 5100

STEP 6: Test with CLI

    inv demo \\
        --corpus_id my_custom_corpus \\
        --engine gpt-4o-mini

STEP 7: Use in web interface

    inv chainlit

    Your corpus will appear as a chat profile option in the web UI.
"""


# ==============================================================================
# PARAMETER TUNING GUIDE
# ==============================================================================

"""
PARAMETER RECOMMENDATIONS BY USE CASE:

For Speed (internal docs, FAQs):
    overwritten_parameters={
        "engine": "gpt-4o-mini",
        "do_refine": False,
        "do_reranking": True,
        "query_pre_reranking_num": 10,
        "query_post_reranking_num": 2,
    }

For Quality (medical, legal, research):
    overwritten_parameters={
        "engine": "gpt-4o",
        "do_refine": True,
        "do_reranking": True,
        "query_pre_reranking_num": 30,
        "query_post_reranking_num": 5,
    }

For Cost Efficiency (large-scale deployment):
    overwritten_parameters={
        "engine": "gpt-4o-mini",
        "do_refine": False,
        "do_reranking": False,
        "query_pre_reranking_num": 10,
        "query_post_reranking_num": 3,
    }

For Balanced (general use):
    overwritten_parameters={
        "engine": "gpt-4o-mini",
        "do_refine": False,
        "do_reranking": True,
        "query_pre_reranking_num": 20,
        "query_post_reranking_num": 3,
    }

PARAMETER EXPLANATIONS:

- engine: LLM model to use
    Options: "gpt-4o", "gpt-4o-mini", "claude-3-5-sonnet-20241022", etc.
    See llm_config.yaml for all available models

- do_refine: Run optional refinement stage
    True = Better quality, higher cost, slower
    False = Faster, cheaper, slightly lower quality

- do_reranking: Rerank search results with LLM
    True = More relevant results, slower, higher cost
    False = Faster, cheaper, may miss some relevant info

- query_pre_reranking_num: Results to retrieve before reranking
    Higher = Better recall, slower retrieval
    Lower = Faster, may miss relevant info
    Typical range: 10-30

- query_post_reranking_num: Results to use after reranking
    Higher = More context for LLM, higher cost
    Lower = Faster, cheaper, less context
    Typical range: 2-5

- retriever_endpoint: Custom retriever URL
    Default: http://localhost:5100/{corpus_id}
    Override if using different host/port
"""


# ==============================================================================
# ICON AND ASSET GUIDELINES
# ==============================================================================

"""
ICON REQUIREMENTS:

For corpus icon (icon_path in Corpus):
    - Format: PNG, JPG, or SVG
    - Size: 512x512px recommended
    - Location: public/img/your_icon.png
    - Can use URL: "https://example.com/icon.png"

For chat starter icons (icon_path in ChatStarter):
    - Format: PNG, JPG, or SVG
    - Size: 64x64px or larger
    - Can use URLs from wikimedia commons, company CDN, etc.
    - Can leave empty string "" if no icon

WHERE TO FIND ICONS:

- Wikimedia Commons: https://commons.wikimedia.org/
- Unsplash: https://unsplash.com/
- Icon libraries: Font Awesome, Material Icons
- Company branding assets
- Custom designed icons

ADDING ICONS TO PROJECT:

1. Place file in: public/img/my_icon.png
2. Reference in corpus: icon_path="/public/img/my_icon.png"
"""
