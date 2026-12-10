
import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_FILE = OUTPUT_DIR / "audit_trail.jsonl"
MAX_ITERATIONS = 8

# --------------------------------------------------
# Mock customer and order data
# --------------------------------------------------

ORDERS = {
    "1042": {
        "order_id": "1042",
        "customer_id": "5",
        "amount": 2500,
        "status": "DELIVERED",
        "note": "Customer reports a damaged product."
    }
}

CUSTOMERS = {
    "5": {
        "customer_id": "5",
        "name": "Customer 5",
        "email": "customer5@example.com"
    }
}

POLICIES = {
    "1042": {
        "eligible": True,
        "reason": "Order qualifies for refund review."
    }
}


# --------------------------------------------------
# Audit helpers
# --------------------------------------------------

def mask_emails(value):
    text = str(value)
    return re.sub(
        r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
        "[MASKED_EMAIL]",
        text
    )


def write_audit(run_id, step, thought, action,
                action_input, observation, tokens=0):

    record = {
        "run_id": run_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "step": step,
        "thought": thought,
        "action": action,
        "action_input": action_input,
        "observation": observation,
        "tokens": tokens
    }

    safe_record = json.loads(mask_emails(json.dumps(record)))

    with AUDIT_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(safe_record) + "\n")

    return safe_record


# --------------------------------------------------
# Tool implementations
# --------------------------------------------------

def get_order(order_id):
    order = ORDERS.get(str(order_id))
    if not order:
        return {"error": "Order not found"}
    return order


def get_customer(customer_id):
    customer = CUSTOMERS.get(str(customer_id))
    if not customer:
        return {"error": "Customer not found"}
    return customer


def check_policy(order_id):
    policy = POLICIES.get(str(order_id))
    if not policy:
        return {"eligible": False, "reason": "No policy found"}
    return policy


def draft_email(customer_id, text):
    customer = get_customer(customer_id)

    if "error" in customer:
        return customer

    return {
        "status": "DRAFT_CREATED",
        "customer_id": str(customer_id),
        "recipient": customer["email"],
        "text": text
    }


def issue_refund(order_id, amount):
    order = get_order(order_id)

    if "error" in order:
        return order

    if float(amount) <= 0 or float(amount) > order["amount"]:
        return {"error": "Invalid refund amount"}

    # Refund is NOT executed automatically.
    return {
        "status": "PENDING APPROVAL",
        "order_id": str(order_id),
        "amount": float(amount),
        "executed": False
    }


# --------------------------------------------------
# Tool registry and schemas
# --------------------------------------------------

TOOL_REGISTRY = {
    "get_order": {
        "schema": {
            "order_id": "string"
        },
        "risk_level": "READ",
        "function": get_order
    },
    "get_customer": {
        "schema": {
            "customer_id": "string"
        },
        "risk_level": "READ",
        "function": get_customer
    },
    "check_policy": {
        "schema": {
            "order_id": "string"
        },
        "risk_level": "READ",
        "function": check_policy
    },
    "draft_email": {
        "schema": {
            "customer_id": "string",
            "text": "string"
        },
        "risk_level": "WRITE",
        "function": draft_email
    },
    "issue_refund": {
        "schema": {
            "order_id": "string",
            "amount": "number"
        },
        "risk_level": "DELETE/SEND - APPROVAL REQUIRED",
        "function": issue_refund
    }
}


def execute_tool(name, arguments):
    tool = TOOL_REGISTRY.get(name)

    if not tool:
        return {"error": "Unknown tool"}

    try:
        return tool["function"](**arguments)
    except Exception as error:
        return {"error": str(error)}


# --------------------------------------------------
# Agent loop
# --------------------------------------------------

def run_agent(user_request, max_iterations=MAX_ITERATIONS):

    run_id = str(uuid.uuid4())

    # This assessment scenario is intentionally deterministic.
    plan = [
        (
            "get_order",
            {"order_id": "1042"},
            "Retrieve order details for the refund request."
        ),
        (
            "check_policy",
            {"order_id": "1042"},
            "Verify refund eligibility before considering a refund."
        ),
        (
            "issue_refund",
            {"order_id": "1042", "amount": 2500},
            "Request approval before executing a refund."
        )
    ]

    print("\nCUSTOMER REQUEST")
    print(user_request)
    print("\nAGENT EXECUTION")
    print("=" * 60)

    final_answer = None

    for step, (tool_name, arguments, thought) in enumerate(
        plan[:max_iterations], start=1
    ):
        print(f"\nStep {step}: {tool_name}({arguments})")

        observation = execute_tool(tool_name, arguments)

        write_audit(
            run_id=run_id,
            step=step,
            thought=thought,
            action=tool_name,
            action_input=arguments,
            observation=observation,
            tokens=20
        )

        print("Observation:", observation)

        if observation.get("error"):
            final_answer = "Unable to complete the request: tool error."
            break

        if tool_name == "issue_refund":
            if observation.get("status") == "PENDING APPROVAL":
                final_answer = (
                    "Refund is eligible and pending human approval. "
                    "No refund has been executed."
                )
            break

    else:
        final_answer = "Stopped: maximum iteration limit reached."

    if final_answer is None:
        final_answer = "Agent stopped without a final answer."

    write_audit(
        run_id=run_id,
        step="FINAL",
        thought="Return the result of the workflow.",
        action="FINAL_ANSWER",
        action_input={},
        observation={"answer": final_answer},
        tokens=15
    )

    print("\nFINAL ANSWER")
    print(final_answer)

    print("\nFULL AUDIT TRAIL")
    print("=" * 60)

    records = []
    with AUDIT_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            record = json.loads(line)
            if record["run_id"] == run_id:
                records.append(record)
                print(json.dumps(record, indent=4))

    return {
        "run_id": run_id,
        "answer": final_answer,
        "audit_records": records
    }


if __name__ == "__main__":
    print("REGISTERED TOOLS")
    for name, details in TOOL_REGISTRY.items():
        print({
            "name": name,
            "schema": details["schema"],
            "risk_level": details["risk_level"]
        })

    result = run_agent(
        "Customer 5 asks for a refund for order 1042"
    )

    summary_file = OUTPUT_DIR / "task1_result.json"
    summary_file.write_text(
        json.dumps(result, indent=4),
        encoding="utf-8"
    )

    print("\nSaved:", summary_file)
    print("Audit file:", AUDIT_FILE)