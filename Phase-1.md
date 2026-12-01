We are going to build a **Scheme Finder** app. For that, we need a clean set of data about government schemes, eligibility rules, and the official sources behind them.

To start with, we need:

- **Scheme source data**  
  Official government portals, PDFs, circulars, and notifications for each scheme.  
  This should include:
  - scheme name
  - state or central level
  - official source URL
  - last verified date
  - language of source
  - scheme status if available

- **Eligibility rule data**  
  Structured rules that explain who qualifies and who does not.  
  This should include:
  - age limits
  - income limits
  - state / district eligibility
  - gender
  - occupation
  - category or community
  - family size
  - student / farmer / senior citizen / worker status
  - any other required condition

- **Benefit and application data**  
  For each scheme, we need:
  - what the user gets
  - how much benefit is provided
  - documents required
  - how to apply
  - official application link
  - deadline or renewal rule if available

- **User profile fields**  
  The minimum questions we ask the user to check eligibility:
  - state
  - age
  - gender
  - income
  - occupation
  - category
  - family size
  - student status
  - disability status if relevant
  - farmer status if relevant

- **Document text for RAG**  
  We need clean text from official sources so the AI can answer follow-up questions.  
  This should be split into chunks and stored with:
  - scheme ID
  - source page or section
  - language
  - citation reference
  - last updated date

- **Review and trust data**  
  Each scheme should have a trust label:
  - verified by reviewer
  - auto-extracted, unreviewed

  We also need:
  - who reviewed it
  - when it was reviewed
  - whether the source changed later

To begin, we should collect only a small set of high-value schemes first, especially central schemes, and keep the data simple and structured. Once that works, we can expand state by state.

The main rule is: **do not trust the LLM to invent scheme details**.  
Eligibility should come from structured data, and explanations should come from official sources only.

The first output of this stage should be a small dataset of schemes with:
- official source
- extracted eligibility rules
- benefits
- documents
- application method
- verification status

That gives us the base for the rules engine, the search layer, and the RAG layer.