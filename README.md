Week 6 Assessment – Enterprise Customer Support Agent
Project Overview
This project implements a customer support agent architecture using tool registration, asynchronous execution, human approval, safety guardrails, and multi-agent routing.

The assessment contains four independent tasks.

Task 1 – Agent Core and Audit Trail
Five registered tools with schemas and risk levels.

Agent loop with a maximum of eight iterations.

Final-answer and terminal-tool stopping conditions.

JSONL audit logging.

Email masking.

Refund requests stop at pending approval.

Output:

Task1_Agent_Core_Audit/outputs/audit_trail.jsonl

Task1_Agent_Core_Audit/outputs/task1_result.json

Task 2 – Parallel Execution and Error Recovery
Async lookup functions.

Parallel execution using asyncio.gather.

Sequential and parallel timing comparison.

Simulated random timeout.

Error returned as an observation.

Maximum two retries.

Three recovery runs.

Output:

Task2_Parallel_Error_Recovery/outputs/parallel_report.json

Task 3 – Human-in-the-Loop and Safety Guards
READ, WRITE, and DELETE/SEND tool classification.

Pending actions stored in SQLite.

Human approval and rejection endpoints.

Input and output validation.

Prompt injection defence.

Per-user limit of five agent runs per hour.

Output:

Task3_HITL_Safety_Guards/outputs/hitl.db

Task3_HITL_Safety_Guards/outputs/write_notifications.jsonl

API endpoints:

POST /agent/run

GET /pending-actions

POST /pending-actions/{id}/approve

POST /pending-actions/{id}/reject

Task 4 – Router and Multi-Agent Design
Refund specialist.

Order-status specialist.

General-information specialist.

Nine routing test cases.

Parallel independent subtasks.

Orchestrator and sub-agent architecture.

Output:

Task4_Router_MultiAgent/outputs/routing_report.json

Installation
From the project root:

python -m pip install -r requirements.txt
Execution
Run Task 1:

python .\Task1_Agent_Core_Audit\main.py
Run Task 2:

python .\Task2_Parallel_Error_Recovery\main.py
Run Task 3 API:

python -m uvicorn Task3_HITL_Safety_Guards.api:app --reload --port 8004
Open API documentation:

http://127.0.0.1:8004/docs

Run Task 4:

python .\Task4_Router_MultiAgent\main.py
Safety Notes
Refunds are not automatically executed by the agent.

Sensitive actions require human approval.

Prompt injection text from order notes is treated as untrusted data.

Customer email addresses are masked in Task 1 audit records.

Task 3 uses a local SQLite database.

All customer and order information is mock assessment data.

No real email or payment transaction is performed.

Important Limitations
The implementation is an assessment prototype. The Task 3 rate limiter uses in-memory state and is intended for a single-process demonstration. A production deployment would require a shared rate-limit store, authentication, stronger input validation, durable audit logging, and transactional approval enforcement.

Conclusion
The project demonstrates tool-based agent execution, bounded asynchronous retries, human approval workflows, security guardrails, and specialist-agent routing using independent, testable Python modules.