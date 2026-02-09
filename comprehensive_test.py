"""
Comprehensive Accuracy Testing - Toughest Test Cases
Focus on ambiguous, edge cases, and real-world scenarios
"""
import sys
import os

project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from engine.nl_to_sql import create_engine
from engine.sql_executor import create_executor

# COMPREHENSIVE TEST CASES - MUCH TOUGHER
COMPREHENSIVE_TESTS = [
    # ===== ASSIGNMENT EXAMPLES (MUST PASS) =====
    {
        "id": 1,
        "query": "What is the average repair cost for rear bumper damages in last 30 days?",
        "must_have": ["avg", "repair_cost", "rear_bumper", "30"],
        "category": "assignment_critical"
    },
    {
        "id": 2,
        "query": "How many vehicles had severe damages on the front panel this month?",
        "must_have": ["count", "severe", "front_bumper", "month"],
        "category": "assignment_critical"
    },
    {
        "id": 3,
        "query": "Which car models have the highest repair cost variance?",
        "must_have": ["variance", "model", "repair_cost"],
        "category": "assignment_critical"
    },
    
    # ===== HIGHLY AMBIGUOUS (NEED CLARIFICATION) =====
    {
        "id": 4,
        "query": "Show me damages",
        "expect_clarification": True,
        "category": "ambiguous_critical"
    },
    {
        "id": 5,
        "query": "Tell me about costs",
        "expect_clarification": True,
        "category": "ambiguous_critical"
    },
    {
        "id": 6,
        "query": "What about Toyota?",
        "expect_clarification": True,
        "category": "ambiguous_critical"
    },
    {
        "id": 7,
        "query": "Cars",
        "expect_clarification": True,
        "category": "ambiguous_critical"
    },
    {
        "id": 8,
        "query": "How many?",
        "expect_clarification": True,
        "category": "ambiguous_critical"
    },
    
    # ===== MODERATELY AMBIGUOUS (COULD GO EITHER WAY) =====
    {
        "id": 9,
        "query": "Repair costs",
        "allow_either": True,  # Could list all or ask clarification
        "category": "ambiguous_moderate"
    },
    {
        "id": 10,
        "query": "Show vehicles",
        "allow_either": True,
        "category": "ambiguous_moderate"
    },
    
    # ===== INFORMAL WORDING (MUST HANDLE) =====
    {
        "id": 11,
        "query": "How many scratches on the front side?",
        "must_have": ["front_bumper", "scratch"],
        "category": "informal"
    },
    {
        "id": 12,
        "query": "Bad damages on hood",
        "must_have": ["bonnet", "severe"],
        "category": "informal"
    },
    {
        "id": 13,
        "query": "Back bumper repairs that cost a lot",
        "must_have": ["rear_bumper", "repair_cost"],
        "category": "informal"
    },
    {
        "id": 14,
        "query": "Cars with dented left doors",
        "must_have": ["door_left", "dent"],
        "category": "informal"
    },
    
    # ===== MISSING CRITICAL INFO (NEED CLARIFICATION OR SMART DEFAULTS) =====
    {
        "id": 15,
        "query": "Average repair cost",
        "allow_either": True,  # Could use default time or ask
        "category": "missing_info"
    },
    {
        "id": 16,
        "query": "Count severe damages",
        "must_have": ["count", "severe"],
        "category": "missing_info"
    },
    {
        "id": 17,
        "query": "Total quote amount",
        "must_have": ["sum", "total_estimated_cost"],
        "category": "missing_info"
    },
    
    # ===== COMPLEX MULTI-TABLE =====
    {
        "id": 18,
        "query": "Which manufacturers have the most approved repairs above 25000?",
        "must_have": ["manufacturer", "approved", "25000"],
        "category": "complex"
    },
    {
        "id": 19,
        "query": "Show me vehicles with damages and their total repair costs",
        "must_have": ["vehicle", "damage", "repair_cost"],
        "category": "complex"
    },
    {
        "id": 20,
        "query": "Average confidence score by panel for moderate damages",
        "must_have": ["avg", "confidence", "panel_name", "moderate"],
        "category": "complex"
    },
    
    # ===== TRICKY EDGE CASES =====
    {
        "id": 21,
        "query": "Vehicles manufactured before 2018 with crack damages",
        "must_have": ["manufacture_year", "2018", "crack"],
        "category": "edge_case"
    },
    {
        "id": 22,
        "query": "Repairs not approved",
        "must_have": ["approved", "false"],
        "category": "edge_case"
    },
    {
        "id": 23,
        "query": "Most expensive single repair",
        "must_have": ["repair_cost", "order by", "limit"],
        "category": "edge_case"
    },
    {
        "id": 24,
        "query": "Vehicles with zero damages",
        "must_have": ["left join", "null"],
        "category": "edge_case"
    },
    
    # ===== TIME-BASED QUERIES =====
    {
        "id": 25,
        "query": "Damages detected last week",
        "must_have": ["detected_at", "interval"],
        "category": "time_based"
    },
    {
        "id": 26,
        "query": "Repairs created yesterday",
        "must_have": ["created_at", "current_date"],
        "category": "time_based"
    },
    
    # ===== AGGREGATION FOCUS =====
    {
        "id": 27,
        "query": "Count of each damage type",
        "must_have": ["count", "damage_type", "group by"],
        "category": "aggregation"
    },
    {
        "id": 28,
        "query": "Average repair cost per manufacturer",
        "must_have": ["avg", "repair_cost", "manufacturer", "group by"],
        "category": "aggregation"
    },
    
    # ===== COMPARISON QUERIES =====
    {
        "id": 29,
        "query": "Which panel has more damages - front or rear bumper?",
        "must_have": ["count", "front_bumper", "rear_bumper"],
        "category": "comparison"
    },
    {
        "id": 30,
        "query": "Compare approved vs rejected repair costs",
        "must_have": ["approved", "repair_cost"],
        "category": "comparison"
    },
]


def run_comprehensive_test():
    """Run comprehensive testing with detailed analysis"""
    print("=" * 100)
    print("COMPREHENSIVE ACCURACY TEST - TOUGHEST CASES")
    print("=" * 100)
    
    engine = create_engine()
    executor = create_executor()
    
    results = {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "clarification_correct": 0,
        "clarification_should_have": 0,
        "sql_errors": 0,
        "by_category": {}
    }
    
    failures = []
    
    for test in COMPREHENSIVE_TESTS:
        results["total"] += 1
        category = test["category"]
        
        if category not in results["by_category"]:
            results["by_category"][category] = {"total": 0, "passed": 0, "failed": 0}
        results["by_category"][category]["total"] += 1
        
        print(f"\n[Test {test['id']}] Category: {category}")
        print(f"Query: {test['query']}")
        
        # Generate SQL
        nl_result = engine.generate_sql(test["query"])
        sql = nl_result.get("sql")
        confidence = nl_result.get("confidence", 0)
        needs_clarification = nl_result.get("needs_clarification", False)
        clarification_q = nl_result.get("clarification_question", "")
        
        # Test logic
        passed = False
        failure_reason = None
        
        # Case 1: Should ask for clarification
        if test.get("expect_clarification"):
            if needs_clarification or not sql:
                print(f"  [PASS] Correctly asked for clarification: {clarification_q}")
                passed = True
                results["clarification_correct"] += 1
            else:
                print(f"  [FAIL] Should have asked for clarification, but generated SQL")
                failure_reason = "Missing clarification"
                results["clarification_should_have"] += 1
        
        # Case 2: Allow either behavior
        elif test.get("allow_either"):
            if sql:
                exec_result = executor.execute(sql)
                if exec_result["success"]:
                    print(f"  [PASS] Generated valid SQL (acceptable for this query)")
                    print(f"  SQL: {sql[:80]}...")
                    passed = True
                else:
                    print(f"  [FAIL] SQL execution error: {exec_result['error'][:50]}")
                    failure_reason = f"SQL error: {exec_result['error']}"
                    results["sql_errors"] += 1
            elif needs_clarification:
                print(f"  [PASS] Asked for clarification (acceptable for this query)")
                passed = True
            else:
                print(f"  [FAIL] No SQL and no clarification")
                failure_reason = "No output"
        
        # Case 3: Must generate valid SQL
        else:
            if not sql:
                print(f"  [FAIL] No SQL generated")
                failure_reason = "No SQL generated"
            else:
                # Check must-have elements
                sql_lower = sql.lower()
                missing = []
                
                for item in test.get("must_have", []):
                    if item.lower() not in sql_lower:
                        missing.append(item)
                
                if missing:
                    print(f"  [FAIL] Missing required elements: {missing}")
                    print(f"  SQL: {sql[:80]}...")
                    failure_reason = f"Missing: {missing}"
                else:
                    # Try execution
                    exec_result = executor.execute(sql)
                    if exec_result["success"]:
                        print(f"  [PASS] SQL valid and executed successfully")
                        print(f"  SQL: {sql[:80]}...")
                        print(f"  Confidence: {confidence:.0%}, Rows: {exec_result['row_count']}")
                        passed = True
                    else:
                        print(f"  [FAIL] SQL execution error: {exec_result['error'][:50]}")
                        print(f"  SQL: {sql}")
                        failure_reason = f"SQL error: {exec_result['error']}"
                        results["sql_errors"] += 1
        
        # Update results
        if passed:
            results["passed"] += 1
            results["by_category"][category]["passed"] += 1
        else:
            results["failed"] += 1
            results["by_category"][category]["failed"] += 1
            failures.append({
                "id": test["id"],
                "query": test["query"],
                "category": category,   
                "reason": failure_reason
            })
    
    # Print Summary
    print("\n" + "=" * 100)
    print("TEST SUMMARY")
    print("=" * 100)
    
    accuracy = (results["passed"] / results["total"]) * 100
    
    print(f"\nOverall Accuracy: {results['passed']}/{results['total']} = {accuracy:.1f}%")
    print(f"Clarification Handling: {results['clarification_correct']} correct, {results['clarification_should_have']} missed")
    print(f"SQL Execution Errors: {results['sql_errors']}")
    
    print("\n" + "-" * 100)
    print("ACCURACY BY CATEGORY:")
    print("-" * 100)
    
    for cat in sorted(results["by_category"].keys()):
        data = results["by_category"][cat]
        cat_acc = (data["passed"] / data["total"]) * 100 if data["total"] > 0 else 0
        
        status = "[EXCELLENT]" if cat_acc >= 90 else "[GOOD]" if cat_acc >= 75 else "[NEEDS WORK]" if cat_acc >= 50 else "[CRITICAL]"
        
        print(f"{cat:25s}: {data['passed']:2d}/{data['total']:2d} = {cat_acc:5.1f}% {status}")
    
    print("\n" + "-" * 100)
    print("FAILED TESTS:")
    print("-" * 100)
    
    if failures:
        for fail in failures:
            print(f"  Test {fail['id']} [{fail['category']}]: {fail['query'][:60]}...")
            print(f"    Reason: {fail['reason']}")
    else:
        print("  None! All tests passed!")
    
    print("\n" + "=" * 100)
    
    if accuracy >= 90:
        print("VERDICT: EXCELLENT - READY FOR SUBMISSION")
    elif accuracy >= 80:
        print("VERDICT: GOOD - Minor improvements recommended")
    elif accuracy >= 70:
        print("VERDICT: ACCEPTABLE - Needs improvement in weak areas")
    else:
        print("VERDICT: NEEDS SIGNIFICANT WORK")
    
    print("=" * 100)
    
    return results, failures


if __name__ == "__main__":
    results, failures = run_comprehensive_test()
