"""
Test runner for AI vendor suggestion tests.

Run all vendor suggestion tests or specific test suites.

Usage:
    # Run all vendor suggestion tests
    python tests/test_vendor_suggestions_runner.py

    # Run only unit tests
    python tests/test_vendor_suggestions_runner.py --unit

    # Run only API tests
    python tests/test_vendor_suggestions_runner.py --api

    # Run only integration tests
    python tests/test_vendor_suggestions_runner.py --integration

    # Run with verbose output
    python tests/test_vendor_suggestions_runner.py --verbose
"""
import sys
import pytest
from pathlib import Path


def run_unit_tests(verbose=False):
    """Run unit tests for VendorSuggester service."""
    print("=" * 70)
    print("Running Unit Tests: VendorSuggester Service")
    print("=" * 70)
    args = ["tests/unit/test_vendor_suggester.py"]
    if verbose:
        args.append("-v")
    return pytest.main(args)


def run_api_tests(verbose=False):
    """Run API endpoint tests."""
    print("=" * 70)
    print("Running API Tests: Vendor Suggestion Endpoints")
    print("=" * 70)
    args = ["tests/api/test_vendor_suggestions.py"]
    if verbose:
        args.append("-v")
    return pytest.main(args)


def run_integration_tests(verbose=False):
    """Run end-to-end integration tests."""
    print("=" * 70)
    print("Running Integration Tests: Complete Vendor Suggestion Flow")
    print("=" * 70)
    args = ["tests/integration/test_vendor_suggestion_flow.py"]
    if verbose:
        args.append("-v")
    return pytest.main(args)


def run_all_tests(verbose=False):
    """Run all vendor suggestion tests."""
    print("\n" + "=" * 70)
    print("AI VENDOR SUGGESTION TEST SUITE")
    print("=" * 70 + "\n")
    
    results = []
    
    # Run unit tests
    results.append(("Unit Tests", run_unit_tests(verbose)))
    print()
    
    # Run API tests
    results.append(("API Tests", run_api_tests(verbose)))
    print()
    
    # Run integration tests
    results.append(("Integration Tests", run_integration_tests(verbose)))
    print()
    
    # Summary
    print("=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    all_passed = True
    for test_name, result in results:
        status = "✓ PASSED" if result == 0 else "✗ FAILED"
        print(f"{test_name}: {status}")
        if result != 0:
            all_passed = False
    
    print("=" * 70)
    
    if all_passed:
        print("\n✓ All vendor suggestion tests passed!")
        return 0
    else:
        print("\n✗ Some tests failed. Review output above.")
        return 1


def main():
    """Main entry point for test runner."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run AI vendor suggestion tests")
    parser.add_argument("--unit", action="store_true", help="Run only unit tests")
    parser.add_argument("--api", action="store_true", help="Run only API tests")
    parser.add_argument("--integration", action="store_true", help="Run only integration tests")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    if args.unit:
        return run_unit_tests(args.verbose)
    elif args.api:
        return run_api_tests(args.verbose)
    elif args.integration:
        return run_integration_tests(args.verbose)
    else:
        return run_all_tests(args.verbose)


if __name__ == "__main__":
    sys.exit(main())

