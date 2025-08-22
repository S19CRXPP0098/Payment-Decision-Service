# scripts/run_evals.py

import json
import httpx

def main():
    with open("evals/testset.json") as f:
        testset = json.load(f)
    url = "http://localhost:8000/payments/decide"
    headers = {"X-API-Key": "testkey"}
    correct = 0
    for case in testset:
        resp = httpx.post(url, json=case["input"], headers=headers)
        result = resp.json()
        match = result["decision"] == case["expected_decision"]
        print(f"Input: {case['input']}")
        print(f"Expected: {case['expected_decision']}, Got: {result['decision']}, Match: {match}")
        if not match:
            print(f"Mismatch: {result}")
        correct += int(match)
    print(f"Accuracy: {correct}/{len(testset)}")

if __name__ == "__main__":
    main()