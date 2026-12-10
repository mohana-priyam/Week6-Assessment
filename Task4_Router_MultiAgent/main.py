
import asyncio
import json
from pathlib import Path


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# SPECIALIST AGENTS
# ============================================================

def refund_agent(request):
    return {
        "agent": "refund_agent",
        "category": "refund",
        "response": "I can help check refund eligibility and approval."
    }


def order_status_agent(request):
    return {
        "agent": "order_status_agent",
        "category": "order-status",
        "response": "I can help check your order and delivery status."
    }


def general_info_agent(request):
    return {
        "agent": "general_info_agent",
        "category": "general-info",
        "response": "I can help with general customer information."
    }


# ============================================================
# ROUTER
# ============================================================

def classify_request(request):
    text = request.lower()

    # Refund-related requests
    if any(word in text for word in [
        "refund",
        "return",
        "money back",
        "reimburse",
        "reimbursement"
    ]):
        return "refund"

    # Order tracking and delivery requests
    if any(word in text for word in [
        "order status",
        "track order",
        "track my order",
        "track my",
        "track",
        "delivery",
        "where is my order",
        "where is my delivery",
        "shipment"
    ]):
        return "order-status"

    # Default route
    return "general-info"


def route_request(request):
    category = classify_request(request)

    if category == "refund":
        return refund_agent(request)

    elif category == "order-status":
        return order_status_agent(request)

    else:
        return general_info_agent(request)


# ============================================================
# ROUTING EVALUATION - 9 TEST CASES
# ============================================================

def evaluate_router():

    test_cases = [
        # Refund tests
        ("I need a refund for my order", "refund"),
        ("Please return my money", "refund"),
        ("Can I get a reimbursement?", "refund"),

        # Order status tests
        ("What is my order status?", "order-status"),
        ("Track my order please", "order-status"),
        ("Where is my delivery?", "order-status"),

        # General information tests
        ("What are your business hours?", "general-info"),
        ("Tell me about your company", "general-info"),
        ("How can I contact support?", "general-info")
    ]

    passed = 0
    results = []

    print("\nROUTING EVALUATION")
    print("=" * 60)

    for request, expected in test_cases:

        predicted = classify_request(request)

        status = "PASS" if predicted == expected else "FAIL"

        if status == "PASS":
            passed += 1

        print(
            f"{request} | Expected: {expected} | "
            f"Predicted: {predicted} | {status}"
        )

        results.append({
            "request": request,
            "expected": expected,
            "predicted": predicted,
            "status": status
        })

    accuracy = passed / len(test_cases) * 100

    print("\nRouting accuracy:", f"{passed}/{len(test_cases)}")
    print("Accuracy percentage:", f"{accuracy:.2f}%")

    return {
        "total_tests": len(test_cases),
        "passed": passed,
        "failed": len(test_cases) - passed,
        "accuracy": accuracy,
        "results": results
    }


# ============================================================
# ORCHESTRATOR AND SUB-AGENT ARCHITECTURE
# ============================================================

def print_architecture():

    print("\nORCHESTRATOR AND SUB-AGENT ARCHITECTURE")
    print("=" * 60)

    architecture = [
        "1. The orchestrator receives the customer request and validates it.",
        "2. The router identifies the request category and selects a specialist.",
        "3. The refund agent handles refund eligibility and approval workflows.",
        "4. The order-status agent handles order and delivery enquiries.",
        "5. The general-info agent handles common customer questions.",
        "6. Parallel sub-agents are useful when independent tasks can run concurrently."
    ]

    for line in architecture:
        print(line)


# ============================================================
# PARALLEL SUB-AGENTS
# ============================================================

async def customer_lookup(customer_id):
    await asyncio.sleep(1)

    return {
        "customer_information": f"Customer {customer_id} is registered."
    }


async def order_lookup(order_id):
    await asyncio.sleep(1)

    return {
        "order_information": f"Order {order_id} is delivered."
    }


async def orchestrator():

    print("\nORCHESTRATOR: Starting two independent tasks")

    # Execute independent sub-agents concurrently
    customer_result, order_result = await asyncio.gather(
        customer_lookup(5),
        order_lookup(1042)
    )

    # Aggregate results
    aggregated_result = {
        **customer_result,
        **order_result
    }

    aggregated_result["combined_answer"] = (
        customer_result["customer_information"]
        + " "
        + order_result["order_information"]
    )

    print("\nAGGREGATED RESULT")

    print(json.dumps(
        aggregated_result,
        indent=4
    ))

    return aggregated_result


# ============================================================
# MAIN EXECUTION
# ============================================================

async def main():

    print("WEEK 6 - TASK 4 ROUTER AND MULTI-AGENT")

    # 1. Evaluate routing
    evaluation = evaluate_router()

    # 2. Print architecture
    print_architecture()

    # 3. Run parallel sub-agents
    aggregated_result = await orchestrator()

    # 4. Create final report
    report = {
        "task": "Task 4 - Router and Multi-Agent Design",
        "routing_evaluation": evaluation,
        "orchestrator_result": aggregated_result,
        "architecture": [
            "Orchestrator receives and validates requests.",
            "Router selects the appropriate specialist agent.",
            "Refund agent handles refund requests.",
            "Order-status agent handles tracking requests.",
            "General-info agent handles general enquiries.",
            "Independent agents execute tasks in parallel."
        ]
    }

    report_path = OUTPUT_DIR / "routing_report.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nREPORT SAVED:", report_path)

    if evaluation["accuracy"] == 100:
        print("\nTASK 4 ROUTING EVALUATION: PASSED")
    else:
        print("\nTASK 4 ROUTING EVALUATION: NEEDS IMPROVEMENT")


if __name__ == "__main__":
    asyncio.run(main())