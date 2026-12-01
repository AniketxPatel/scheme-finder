Implement the **User Profile Model**.

This model represents the user and acts as the single source of truth for eligibility checks. Every feature in the application will use this profile.

### Store the following information

- State
- District (optional)
- Age
- Gender
- Annual income
- Occupation
- Social category
- Family size
- Student status
- Farmer status
- Disability status
- Marital status (optional)

### Requirements

- Keep field names simple and consistent.
- Mark required and optional fields correctly.
- Validate input values (age, income, etc.).
- Make the model easy to extend with new fields later.
- Do not store unnecessary personal information.

### Goal

Create one reusable profile model that every eligibility check in the application will use. This model will be passed to the rules engine to determine which schemes the user qualifies for.