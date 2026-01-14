#!/usr/bin/env python3
"""
Comprehensive test runner for EventAI Backend.

This script runs all tests in the proper order and provides a summary of results.
"""

import asyncio
import sys
import os
import subprocess
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

class TestRunner:
    def __init__(self):
        self.results = {}
        self.test_dir = Path(__file__).parent
        
    def run_python_test(self, test_file, category):
        """Run a Python test file and capture results"""
        print(f"\n🧪 Running {category}: {test_file.name}")
        print("=" * 60)
        
        try:
            # Run the test file
            result = subprocess.run(
                [sys.executable, str(test_file)],
                capture_output=True,
                text=True,
                cwd=str(backend_dir)
            )
            
            # Store results
            self.results[f"{category}/{test_file.name}"] = {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
            
            if result.returncode == 0:
                print(f"✅ {test_file.name} - PASSED")
            else:
                print(f"❌ {test_file.name} - FAILED")
                if result.stderr:
                    print(f"Error: {result.stderr}")
            
            return result.returncode == 0
            
        except Exception as e:
            print(f"❌ Error running {test_file.name}: {e}")
            self.results[f"{category}/{test_file.name}"] = {
                "success": False,
                "error": str(e)
            }
            return False
    
    def run_shell_script(self, script_file, category):
        """Run a shell script test and capture results"""
        print(f"\n🧪 Running {category}: {script_file.name}")
        print("=" * 60)
        
        try:
            # Make script executable
            os.chmod(script_file, 0o755)
            
            # Run the script
            result = subprocess.run(
                [str(script_file)],
                capture_output=True,
                text=True,
                cwd=str(backend_dir)
            )
            
            # Store results
            self.results[f"{category}/{script_file.name}"] = {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
            
            if result.returncode == 0:
                print(f"✅ {script_file.name} - PASSED")
            else:
                print(f"❌ {script_file.name} - FAILED")
                if result.stderr:
                    print(f"Error: {result.stderr}")
            
            return result.returncode == 0
            
        except Exception as e:
            print(f"❌ Error running {script_file.name}: {e}")
            self.results[f"{category}/{script_file.name}"] = {
                "success": False,
                "error": str(e)
            }
            return False
    
    def run_all_tests(self):
        """Run all tests in the proper order"""
        print("🚀 EventAI Backend Test Suite")
        print("=" * 70)
        print("Running comprehensive tests for all backend components...")
        
        # Test categories in order of dependency
        test_categories = [
            ("unit", "Unit Tests"),
            ("firebase", "Firebase Tests"),
            ("api", "API Tests"),
            ("integration", "Integration Tests")
        ]
        
        total_tests = 0
        passed_tests = 0
        
        for category, description in test_categories:
            category_dir = self.test_dir / category
            if not category_dir.exists():
                print(f"\n⚠️  {description} directory not found: {category_dir}")
                continue
                
            print(f"\n📁 {description}")
            print("-" * 40)
            
            # Find Python test files
            python_tests = list(category_dir.glob("test_*.py"))
            shell_tests = list(category_dir.glob("*.sh"))
            
            for test_file in python_tests:
                if self.run_python_test(test_file, category):
                    passed_tests += 1
                total_tests += 1
            
            for test_file in shell_tests:
                if self.run_shell_script(test_file, category):
                    passed_tests += 1
                total_tests += 1
        
        # Run script tests
        scripts_dir = backend_dir / "scripts"
        if scripts_dir.exists():
            print(f"\n📁 Script Tests")
            print("-" * 40)
            shell_scripts = list(scripts_dir.glob("*.sh"))
            for script_file in shell_scripts:
                if self.run_shell_script(script_file, "scripts"):
                    passed_tests += 1
                total_tests += 1
        
        return total_tests, passed_tests
    
    def print_summary(self, total_tests, passed_tests):
        """Print test summary"""
        print("\n" + "=" * 70)
        print("📊 TEST SUMMARY")
        print("=" * 70)
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {total_tests - passed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests*100):.1f}%" if total_tests > 0 else "No tests run")
        
        if passed_tests == total_tests and total_tests > 0:
            print("\n🎉 ALL TESTS PASSED!")
            print("Your backend is working correctly.")
        elif passed_tests > 0:
            print(f"\n⚠️  {total_tests - passed_tests} tests failed.")
            print("Check the output above for details.")
        else:
            print("\n❌ All tests failed or no tests were run.")
            print("Check your test setup and configuration.")
        
        print("\n" + "=" * 70)
        
        # Print detailed results for failed tests
        failed_tests = [name for name, result in self.results.items() if not result.get("success", False)]
        if failed_tests:
            print("\n❌ FAILED TESTS:")
            for test_name in failed_tests:
                result = self.results[test_name]
                print(f"  - {test_name}")
                if "error" in result:
                    print(f"    Error: {result['error']}")
                elif result.get("stderr"):
                    print(f"    Error: {result['stderr'].strip()}")

def main():
    """Main test runner function"""
    runner = TestRunner()
    total_tests, passed_tests = runner.run_all_tests()
    runner.print_summary(total_tests, passed_tests)
    
    # Exit with appropriate code
    if passed_tests == total_tests and total_tests > 0:
        sys.exit(0)  # Success
    else:
        sys.exit(1)  # Failure

if __name__ == "__main__":
    main()
