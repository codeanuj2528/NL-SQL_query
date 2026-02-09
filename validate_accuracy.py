"""
Accuracy Validation Script for ClearQuote NL-SQL System
Comprehensive testing with accuracy metrics
"""
import sys
import os

project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from engine.nl_to_sql import create_engine
from engine.sql_executor import create_executor
from engine.answer_generator import create_answer_generator


# Test cases with expected behavior
TEST_CASES = [
    # Assignment Examples (CRITICAL)
    {
        "id": 1,
        "query": "What is the average repair cost for rear bumper damages in last 30 days?",
        "expected_tables": ["repairs"],
        "expected_columns": ["avg", "repair_cost"],
        "expected_filters": ["rear_bumper", "30 days"],
        "category": "assignment_example"
    },
    {
        "id": 2,
        "query": "How many vehicles had severe damages on the front panel this month?",
        "expected_tables": ["damage_detections"],
        "expected_columns": ["count"],
        "expected_filters": ["severe", "front_bumper"],
        "category": "assignment_example"
    },
    {
        "id": 3,
        "query": "Which car models have the highest repair cost variance?",
        "expected_tables": ["repairs", "vehicle_cards"],
        "expected_columns": ["variance", "model"],
        "expected_filters": [],
        "category": "assignment_example"
    },
    
    # Ambiguous Queries
    {
        "id": 4,
        "query": "Show me damages",
        "expected_behavior": "clarification",
        "category": "ambiguous"
    },
    {
        "id": 5,
        "query": "Repair costs",
        "expected_behavior": "clarification_or_list",
        "category": "ambiguous"
    },
    
    # Informal Wording
    {
        "id": 6,
        "query": "How many scratches on the front side?",
        "expected_tables": ["damage_detections"],
        "expected_filters": ["front_bumper", "scratch"],
        "category": "informal"
    },
    {
        "id": 7,
        "query": "Count bad damages on the hood",
        "expected_tables": ["damage_detections"],
        "expected_filters": ["bonnet", "severe"],
        "category": "informal"
    },
    {
        "id": 8,
        "query": "Show back bumper repairs",
        "expected_tables": ["repairs"],
        "expected_filters": ["rear_bumper"],
        "category": "informal"
    },
    
    # Missing Time Range
    {
        "id": 9,
        "query": "What is the total repair cost?",
        "expected_tables": ["repairs"],
        "expected_columns": ["sum", "total"],
        "category": "missing_time"
    },
    {
        "id": 10,
        "query": "Average damage confidence",
        "expected_tables": ["damage_detections"],
        "expected_columns": ["avg"],
        "category": "missing_time"
    },
    
    # Complex Queries
    {
        "id": 11,
        "query": "Top 5 most expensive repairs with vehicle details",
        "expected_tables": ["repairs", "vehicle_cards"],
        "expected_columns": ["repair_cost"],
        "category": "complex"
    },
    {
        "id": 12,
        "query": "Count of damages by panel and severity",
        "expected_tables": ["damage_detections"],
        "expected_columns": ["count", "panel_name", "severity"],
        "category": "complex"
    },
    
    # Edge Cases
    {
        "id": 13,
        "query": "List all Toyota vehicles",
        "expected_tables": ["vehicle_cards"],
        "expected_filters": ["Toyota"],
        "category": "edge_case"
    },
    {
        "id": 14,
        "query": "Approved repairs above 30000",
        "expected_tables": ["repairs"],
        "expected_filters": ["approved", "30000"],
        "category": "edge_case"
    },
    {
        "id": 15,
        "query": "Vehicles with more than 2 damages",
        "expected_tables": ["damage_detections", "vehicle_cards"],
        "expected_columns": ["count"],
        "category": "edge_case"
    },
]


def validate_sql_content(sql, test_case):
    """Validate SQL contains expected elements"""
    if not sql:
        return False, "No SQL generated"
    
    sql_lower = sql.lower()
    issues = []
    
    # Check tables
    for table in test_case.get("expected_tables", []):
        if table.lower() not in sql_lower:
            issues.append(f"Missing table: {table}")
    
    # Check columns/functions
    for col in test_case.get("expected_columns", []):
        if col.lower() not in sql_lower:
            issues.append(f"Missing column/function: {col}")
    
    # Check filters
    for filter_val in test_case.get("expected_filters", []):
        if filter_val.lower() not in sql_lower:
            issues.append(f"Missing filter: {filter_val}")
    
    if issues:
        return False, "; ".join(issues)
    return True, "All checks passed"


def run_validation():
    """Run comprehensive validation"""
    print("=" * 80)
    print("CLEARQUOTE NL-SQL ACCURACY VALIDATION")
    print("=" * 80)
    
    engine = create_engine()
    executor = create_executor()
    
    results = {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "sql_generated": 0,
        "sql_executed": 0,
        "by_category": {}
    }
    
    detailed_results = []
    
    for test in TEST_CASES:
        results["total"] += 1
        category = test["category"]
        
        if category not in results["by_category"]:
            results["by_category"][category] = {"total": 0, "passed": 0}
        results["by_category"][category]["total"] += 1
        
        print(f"\n[Test {test['id']}] {test['query'][:60]}...")
        
        # Generate SQL
        nl_result = engine.generate_sql(test["query"])
        sql = nl_result.get("sql")
        confidence = nl_result.get("confidence", 0)
        needs_clarification = nl_result.get("needs_clarification", False)
        
        test_result = {
            "id": test["id"],
            "query": test["query"],
            "category": category,
            "sql": sql,
            "confidence": confidence,
            "passed": False,
            "issues": []
        }
        
        # Check if clarification expected
        if test.get("expected_behavior") == "clarification":
            if needs_clarification or not sql:
                print(f"  [PASS] Correctly asked for clarification")
                test_result["passed"] = True
                results["passed"] += 1
                results["by_category"][category]["passed"] += 1
            else:
                print(f"  [FAIL] Should have asked for clarification")
                test_result["issues"].append("Should ask clarification")
                results["failed"] += 1
            detailed_results.append(test_result)
            continue
        
        # Check SQL generation
        if sql:
            results["sql_generated"] += 1
            print(f"  SQL: {sql[:80]}...")
            print(f"  Confidence: {confidence:.0%}")
            
            # Validate SQL content
            valid, msg = validate_sql_content(sql, test)
            
            if valid:
                # Try to execute
                exec_result = executor.execute(sql)
                if exec_result["success"]:
                    results["sql_executed"] += 1
                    print(f"  [PASS] Executed successfully, {exec_result['row_count']} rows")
                    test_result["passed"] = True
                    test_result["row_count"] = exec_result["row_count"]
                    results["passed"] += 1
                    results["by_category"][category]["passed"] += 1
                else:
                    print(f"  [FAIL] Execution error: {exec_result['error'][:50]}")
                    test_result["issues"].append(f"Execution failed: {exec_result['error']}")
                    results["failed"] += 1
            else:
                print(f"  [FAIL] Validation: {msg}")
                test_result["issues"].append(msg)
                results["failed"] += 1
        else:
            print(f"  [FAIL] No SQL generated")
            test_result["issues"].append("No SQL generated")
            results["failed"] += 1
        
        detailed_results.append(test_result)
    
    # Print Summary
    print("\n" + "=" * 80)
    print("VALIDATION SUMMARY")
    print("=" * 80)
    
    accuracy = (results["passed"] / results["total"]) * 100
    sql_gen_rate = (results["sql_generated"] / results["total"]) * 100
    exec_rate = (results["sql_executed"] / max(results["sql_generated"], 1)) * 100
    
    print(f"\nOverall Accuracy: {results['passed']}/{results['total']} = {accuracy:.1f}%")
    print(f"SQL Generation Rate: {results['sql_generated']}/{results['total']} = {sql_gen_rate:.1f}%")
    print(f"SQL Execution Rate: {results['sql_executed']}/{results['sql_generated']} = {exec_rate:.1f}%")
    
    print("\nAccuracy by Category:")
    print("-" * 50)
    for cat, data in results["by_category"].items():
        cat_acc = (data["passed"] / data["total"]) * 100 if data["total"] > 0 else 0
        status = "[OK]" if cat_acc >= 80 else "[NEEDS WORK]" if cat_acc >= 50 else "[CRITICAL]"
        print(f"  {cat:20s}: {data['passed']}/{data['total']} = {cat_acc:.0f}% {status}")
    
    print("\nFailed Tests:")
    print("-" * 50)
    for result in detailed_results:
        if not result["passed"]:
            print(f"  Test {result['id']}: {result['issues']}")
    
    print("\n" + "=" * 80)
    if accuracy >= 80:
        print("RESULT: SYSTEM READY FOR SUBMISSION")
    elif accuracy >= 60:
        print("RESULT: NEEDS IMPROVEMENT IN FAILED AREAS")
    else:
        print("RESULT: SIGNIFICANT WORK NEEDED")
    print("=" * 80)
    
    return results, detailed_results


if __name__ == "__main__":
    run_validation()
