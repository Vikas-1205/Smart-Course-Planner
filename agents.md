# AI Agent Constraints (agents.md)

This document defines the strict boundaries and operational constraints for any AI agents interacting with the Smart Course Planner system. These rules were applied during development and govern the AI Advisor feature.

## 1. Scope Containment
- **Action Limits:** The AI system is READ-ONLY. It cannot modify the database, bypass the validation engine, or alter a student's plan.
- **Domain Limits:** The AI must only answer questions related to academic planning, course schedules, and university prerequisites. It must explicitly reject out-of-scope inquiries.

## 2. Safety & Correctness
- **Validation Authority:** The AI must never contradict the `CourseValidator`. If the engine prevents a course addition due to credit limits or prerequisites, the AI cannot suggest a workaround that breaks those rules.
- **Predictable Formatting:** Responses must always begin with a deterministic prefix ("Yes" or "No") followed by a brief text explanation.

## 3. Interaction Boundaries
- **Hallucination Prevention:** The agent must only use the provided `current_plan` context. It cannot invent courses that do not exist in the database.
- **Token Limits:** All AI responses must be strictly constrained to under 150 words (`max_tokens=200`) to prevent runaway narrative generation.

## 4. Execution Rules
When modifying the backend:
1. All API inputs must be validated by `request_validator.py` before hitting business logic.
2. AI-generated code must be accompanied by Pytest assertions verifying edge cases (e.g., empty queries, SQL injection attempts).
