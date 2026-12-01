We are building the next small part of **Scheme Finder**.

This step is only about implementing the ability to return **one complete scheme detail** when a scheme ID is provided.

## What this part should do

The app should return one scheme record with:

- scheme name
- category
- level: central / state / district
- state or jurisdiction
- short description
- benefit summary
- eligibility summary
- documents required
- how to apply
- official source link
- last verified date
- review status

## Goal of this part

The user should be able to open one scheme and see all important details in one place.

This should act as the main source of truth for a single scheme.

## What to take care of

- return only one scheme at a time
- handle invalid scheme IDs cleanly
- keep source link visible
- keep last verified date visible
- do not hide missing data
- do not invent details
- do not let the LLM fill in gaps
- if information is missing, show that it is missing
- keep the format consistent for every scheme

## What this part enables later

- scheme detail page
- eligibility explanation
- RAG answers grounded in official text
- source-based citations
- admin review and trust labels

## Done means

- one scheme can be opened and viewed completely
- the app shows the full scheme record correctly
- bad IDs do not crash the app
- missing values are handled safely

This part should stay small and focused before moving to eligibility logic.