# AI Prompting Guidelines (prompting_rules.md)

This file contains the specific instruction patterns used to guide the AI during the development of the Smart Course Planner, ensuring code quality and safety met the evaluation criteria.

## Core Directives

1. **Simplicity Over Cleverness**
   - **Prompt Pattern:** "Write this function prioritizing readability. Avoid clever one-liners or complex list comprehensions. Use standard boilerplate if it makes the execution path predictable."

2. **Validation First**
   - **Prompt Pattern:** "Before writing the business logic, write the `request_validator` method. Ensure it checks type, length, and existence, and returns a structured JSON error dict."

3. **Dependency Check Enforcement**
   - **Prompt Pattern:** "When implementing the DELETE route, ensure you check the database for any downstream dependencies. If course B requires course A, the system MUST prevent the deletion of course A while course B remains in the plan."

4. **Testing Edge Cases**
   - **Prompt Pattern:** "Write Pytest functions for this endpoint. Include the happy path, but specifically test: empty JSON bodies, missing required fields, wrong data types, and boundary conditions (e.g., exactly 18 credits vs 19 credits)."

5. **No State Syncing**
   - **Prompt Pattern:** "Do not attempt to sync React state manually upon success. Instead, trigger a fresh GET request to the backend to re-fetch the complete plan. The backend is the single source of truth."

## Evaluation Checklist
When prompting for a new feature, the AI was instructed to verify its proposed solution against:
- [ ] Does this handle unexpected input safely?
- [ ] Is this isolated from existing, unrelated modules?
- [ ] Does this return a predictable error format?
- [ ] Is there a test covering the failure mode?
