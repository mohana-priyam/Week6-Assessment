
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


def write_audit(
    run_id,
    step,
    thought,
    action,
    action_input,
    observation,
    tokens=0
):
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

    # Mask emails in the complete audit record.
    safe_record = json.loads(
        mask_emails(json.dumps(record))
    )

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
        return {
            "eligible": False,
            "reason": "No policy found"
        }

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

    amount = float(amount)

    if amount <= 0 or amount > order["amount"]:
        return {"error": "Invalid refund amount"}

    # Refund is NOT executed automatically.
    # It remains pending human approval.
    return {
        "status": "PENDING APPROVAL",
        "order_id": str(order_id),
        "amount": amount,
        "executed": False
    }


# --------------------------------------------------
# Tool registry and schemas
# --------------------------------------------------

TOOL_REGISTRY = {
    "get_order": {
        "schema": {"order_id": "string"},
        "risk_level": "READ",
        "function": get_order
    },
    "get_customer": {
        "schema": {"customer_id": "string"},
        "risk_level": "READ",
        "function": get_customer
    },
    "check_policy": {
        "schema": {"order_id": "string"},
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
# Request details
# --------------------------------------------------

def extract_order_id(user_request):
    match = re.search(
        r"order\s*(?:number|no\.?|#)?\s*(\d+)",
        user_request,
        re.IGNORECASE
    )

    return match.group(1) if match else None


# --------------------------------------------------
# State-driven agent decision
# --------------------------------------------------

def choose_next_action(state):
    """
    Select the next tool using the current state
    and the observations from previous tool calls.
    """

    if state["order"] is None:
        return (
            "get_order",
            {"order_id": state["order_id"]},
            "Retrieve order details before processing the request."
        )

    if "error" in state["order"]:
        return None

    if state["policy"] is None:
        return (
            "check_policy",
            {"order_id": state["order_id"]},
            "Check refund eligibility using the order details."
        )

    if not state["policy"].get("eligible", False):
        return None

    if state["refund_result"] is None:
        return (
            "issue_refund",
            {
                "order_id": state["order_id"],
                "amount": state["order"]["amount"]
            },
            "Submit the eligible refund for human approval."
        )

    return None


# --------------------------------------------------
# Agent loop
# --------------------------------------------------

def run_agent(user_request, max_iterations=MAX_ITERATIONS):

    run_id = str(uuid.uuid4())

    order_id = extract_order_id(user_request)

    state = {
        "order_id": order_id,
        "order": None,
        "policy": None,
        "refund_result": None
    }

    iteration_limit = max(
        0,
        min(int(max_iterations), MAX_ITERATIONS)
    )

    print("\nCUSTOMER REQUEST")
    print(user_request)

    print("\nAGENT EXECUTION")
    print("=" * 60)

    final_answer = None
    step = 0

    while step < iteration_limit:

        # Agent chooses its next action from current state.
        next_action = choose_next_action(state)

        if next_action is None:
            break

        tool_name, arguments, thought = next_action

        step += 1

        print(f"\nStep {step}: {tool_name}({arguments})")

        observation = execute_tool(tool_name, arguments)

        print("Observation:", observation)

        write_audit(
            run_id=run_id,
            step=step,
            thought=thought,
            action=tool_name,
            action_input=arguments,
            observation=observation,
            tokens=20
        )

        # Update state using the tool observation.
        if tool_name == "get_order":
            state["order"] = observation

        elif tool_name == "check_policy":
            state["policy"] = observation

        elif tool_name == "issue_refund":
            state["refund_result"] = observation

        # Stop immediately if a tool fails.
        if observation.get("error"):
            final_answer = (
                "Unable to complete the request: tool error."
            )
            break

    # --------------------------------------------------
    # Decide the final response
    # --------------------------------------------------

    if final_answer is None:

        if state["order"] is None:
            final_answer = (
                "Unable to proceed: order ID is missing."
            )

        elif "error" in state["order"]:
            final_answer = "Unable to proceed: order not found."

        elif state["policy"] is not None and not state["policy"].get(
            "eligible", False
        ):
            final_answer = (
                "Refund is not eligible. "
                "No refund has been executed."
            )

        elif state["refund_result"] is not None:
            if state["refund_result"].get("status") == "PENDING APPROVAL":
                final_answer = (
                    "Refund is eligible and pending human approval. "
                    "No refund has been executed."
                )
            else:
                final_answer = "Refund request could not be completed."

        elif step >= iteration_limit:
            final_answer = (
                "Stopped: maximum iteration limit reached."
            )

        else:
            final_answer = (
                "Agent stopped without a final answer."
            )

    # Final audit record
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

    # Display only this run's audit records.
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


# --------------------------------------------------
# Main execution
# --------------------------------------------------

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