
import asyncio
import json
import random
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

REPORT_FILE = OUTPUT_DIR / "parallel_report.json"

# --------------------------------------------------
# Mock asynchronous lookup tools
# --------------------------------------------------

async def get_order(order_id):
    await asyncio.sleep(1)
    return {
        "order_id": order_id,
        "status": "DELIVERED",
        "amount": 2500
    }


async def get_customer(customer_id):
    await asyncio.sleep(1)
    return {
        "customer_id": customer_id,
        "name": "Customer 5"
    }


async def check_policy(order_id):
    await asyncio.sleep(1)
    return {
        "order_id": order_id,
        "eligible": True
    }


# --------------------------------------------------
# Sequential and parallel execution
# --------------------------------------------------

async def run_sequential():
    start = asyncio.get_running_loop().time()

    order = await get_order("1042")
    customer = await get_customer("5")
    policy = await check_policy("1042")

    elapsed = asyncio.get_running_loop().time() - start

    return {
        "order": order,
        "customer": customer,
        "policy": policy,
        "seconds": round(elapsed, 2)
    }


async def run_parallel():
    start = asyncio.get_running_loop().time()

    order, customer, policy = await asyncio.gather(
        get_order("1042"),
        get_customer("5"),
        check_policy("1042")
    )

    elapsed = asyncio.get_running_loop().time() - start

    return {
        "order": order,
        "customer": customer,
        "policy": policy,
        "seconds": round(elapsed, 2)
    }


# --------------------------------------------------
# Random failure and bounded retry
# --------------------------------------------------

async def unreliable_tool(run_number, fail_first_attempt):
    await asyncio.sleep(0.2)

    if fail_first_attempt:
        raise TimeoutError("timeout")

    return {
        "status": "SUCCESS",
        "run": run_number
    }


async def call_with_retry(run_number, max_retries=2):
    attempts = 0
    observations = []

    # Deterministic simulation: first attempt of run 1 fails.
    fail_first_attempt = (run_number == 1)

    while attempts <= max_retries:
        try:
            result = await unreliable_tool(
                run_number,
                fail_first_attempt and attempts == 0
            )
            observations.append({
                "attempt": attempts + 1,
                "observation": result
            })
            return {
                "run": run_number,
                "status": "SUCCESS",
                "attempts": attempts + 1,
                "observations": observations
            }

        except TimeoutError as error:
            attempts += 1
            error_observation = {
                "error": str(error),
                "attempt": attempts
            }

            observations.append(error_observation)

            print(
                f"Run {run_number}: Tool failed: {error} "
                f"-> retry {attempts}"
            )

            if attempts > max_retries:
                return {
                    "run": run_number,
                    "status": "FAILED",
                    "attempts": attempts,
                    "observations": observations
                }

    return {
        "run": run_number,
        "status": "FAILED",
        "attempts": attempts,
        "observations": observations
    }


# --------------------------------------------------
# Main assessment execution
# --------------------------------------------------

async def main():

    print("\nSEQUENTIAL EXECUTION")
    sequential = await run_sequential()
    print("Sequential time:", sequential["seconds"], "seconds")

    print("\nPARALLEL EXECUTION")
    parallel = await run_parallel()
    print("Parallel time:", parallel["seconds"], "seconds")

    time_saved = round(
        sequential["seconds"] - parallel["seconds"], 2
    )

    print("\nTIME COMPARISON")
    print(
        f"Sequential {sequential['seconds']} s | "
        f"Parallel {parallel['seconds']} s"
    )
    print("Time saved:", time_saved, "seconds")

    print("\nERROR RECOVERY - THREE RUNS")

    results = []

    for run_number in range(1, 4):
        result = await call_with_retry(run_number)
        results.append(result)
        print(json.dumps(result, indent=4))

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "sequential_seconds": sequential["seconds"],
        "parallel_seconds": parallel["seconds"],
        "time_saved_seconds": time_saved,
        "sequential_results": sequential,
        "parallel_results": parallel,
        "retry_runs": results,
        "all_runs_completed_without_crash": True
    }

    REPORT_FILE.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print("\nREPORT SAVED:", REPORT_FILE)


if __name__ == "__main__":
    asyncio.run(main())