Week 6 Assessment – Enterprise Customer Support Agent
Project Overview
This project implements an enterprise customer support agent architecture using tool registration, asynchronous execution, human approval workflows, safety guardrails, and multi-agent routing.

The assessment contains four independent tasks.

Project Structure
Week6Assessment/
│
├── Task1_Agent_Core_Audit/
│   ├── main.py
│   └── outputs/
│       ├── audit_trail.jsonl
│       └── task1_result.json
│
├── Task2_Parallel_Error_Recovery/
│   ├── main.py
│   └── outputs/
│       └── parallel_report.json
│
├── Task3_HITL_Safety_Guards/
│   ├── main.py
│   ├── api.py
│   └── outputs/
│       └── hitl.db
│
├── Task4_Router_MultiAgent/
│   ├── main.py
│   └── outputs/
│       └── routing_report.json
│
├── requirements.txt
└── README.md
Task 1 – Agent Core and Audit Trail
Five registered tools with schemas and risk levels.

State-driven agent execution loop.

Maximum of eight iterations.

Tool-error and stopping-condition handling.

JSONL audit logging with timestamps.

Customer email masking.

Refund requests remain pending human approval.

Outputs:

Task1_Agent_Core_Audit/outputs/audit_trail.jsonl

Task1_Agent_Core_Audit/outputs/task1_result.json

Task 2 – Parallel Execution and Error Recovery
Asynchronous tool execution.

Parallel execution using asyncio.gather.

Sequential and parallel execution-time comparison.

Simulated tool timeout and error recovery.

Bounded retry mechanism.

Three recovery test runs.

Output:

Task2_Parallel_Error_Recovery/outputs/parallel_report.json

Task 3 – Human-in-the-Loop and Safety Guards
READ, WRITE, and DELETE/SEND tool classification.

Pending actions stored in SQLite.

Human approval and rejection workflows.

FastAPI endpoints for agent execution and pending actions.

Input and output validation.

Prompt injection defence.

Per-user limit of five agent runs per hour.

Notifications displayed when WRITE actions are processed.

Output:

Task3_HITL_Safety_Guards/outputs/hitl.db

API Endpoints:

Method	Endpoint
POST	/agent/run
GET	/pending-actions
POST	/pending-actions/{id}/approve
POST	/pending-actions/{id}/reject
Task 4 – Router and Multi-Agent
Refund specialist agent.

Order-status specialist agent.

General-information specialist agent.

Nine routing test cases.

Parallel execution of independent subtasks.

Orchestrator and sub-agent architecture.

Output:

Task4_Router_MultiAgent/outputs/routing_report.json

Installation
Run from the project root:

python -m pip install -r requirements.txt
Execution Instructions
Run Task 1

python .\Task1_Agent_Core_Audit\main.py
Run Task 2

python .\Task2_Parallel_Error_Recovery\main.py
Run Task 3 API

python -m uvicorn Task3_HITL_Safety_Guards.api:app --reload --port 8004
Open API documentation:

http://127.0.0.1:8004/docs

Run Task 4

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
This implementation is an assessment prototype.

The Task 3 rate limiter uses in-memory state and is intended for a single-process demonstration.

A production deployment would require authentication, a shared rate-limit store, stronger input validation, durable audit logging, and transactional approval enforcement.

Conclusion
The project demonstrates tool-based agent execution, bounded asynchronous retries, human approval workflows, security guardrails, and specialist-agent routing using independent and testable Python modules.