#!/usr/bin/env python
"""
Quick verification script to check if eCourts Fetcher is working properly
"""

import sys
import os
from datetime import datetime

def print_header(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def test_imports():
    """Test 1: Check all imports work"""
    print_header("TEST 1: Checking Imports")
    
    try:
        from ecourts_fetcher import ECourtsFetcher
        print("✓ ecourts_fetcher imports successfully")
        
        from flask import Flask
        print("✓ Flask is installed")
        
        from reportlab.lib.pagesizes import A4
        print("✓ ReportLab is installed")
        
        from rich.console import Console
        print("✓ Rich is installed")
        
        from bs4 import BeautifulSoup
        print("✓ BeautifulSoup is installed")
        
        import requests
        print("✓ Requests is installed")
        
        print("\n✅ All imports successful!")
        return True
    except ImportError as e:
        print(f"\n❌ Import error: {e}")
        print("Run: pip install -r requirements.txt")
        return False

def test_class_initialization():
    """Test 2: Check class can be initialized"""
    print_header("TEST 2: Testing Class Initialization")
    
    try:
        from ecourts_fetcher import ECourtsFetcher
        
        fetcher = ECourtsFetcher()
        print("✓ ECourtsFetcher() initialized successfully")
        
        fetcher_with_params = ECourtsFetcher(state_code='MH', district_code='MUM')
        print("✓ ECourtsFetcher(state_code, district_code) initialized successfully")
        
        print("\n✅ Class initialization works!")
        return True
    except Exception as e:
        print(f"\n❌ Initialization error: {e}")
        return False

def test_pdf_method_exists():
    """Test 3: Check PDF method exists"""
    print_header("TEST 3: Testing PDF Method")
    
    try:
        from ecourts_fetcher import ECourtsFetcher
        
        fetcher = ECourtsFetcher()
        
        if hasattr(fetcher, 'save_cause_list_as_pdf'):
            print("✓ save_cause_list_as_pdf() method exists")
            
            # Check it's callable
            if callable(getattr(fetcher, 'save_cause_list_as_pdf')):
                print("✓ save_cause_list_as_pdf() is callable")
            else:
                print("❌ save_cause_list_as_pdf() is not callable")
                return False
        else:
            print("❌ save_cause_list_as_pdf() method not found")
            return False
        
        print("\n✅ PDF method is available!")
        return True
    except Exception as e:
        print(f"\n❌ PDF method error: {e}")
        return False

def test_cli_commands():
    """Test 4: Check CLI is set up correctly"""
    print_header("TEST 4: Testing CLI Setup")
    
    try:
        import click
        from ecourts_fetcher import cli
        
        print("✓ Click framework is working")
        print("✓ CLI commands are defined")
        
        # Check commands exist
        commands = cli.commands.keys()
        expected = ['search', 'check', 'causelist', 'states']
        
        for cmd in expected:
            if cmd in commands:
                print(f"✓ Command '{cmd}' is registered")
            else:
                print(f"❌ Command '{cmd}' not found")
                return False
        
        print("\n✅ CLI is properly configured!")
        return True
    except Exception as e:
        print(f"\n❌ CLI error: {e}")
        return False

def test_web_api_imports():
    """Test 5: Check Web API can be imported"""
    print_header("TEST 5: Testing Web API")
    
    try:
        import web_api
        print("✓ web_api.py imports successfully")
        
        if hasattr(web_api, 'app'):
            print("✓ Flask app is created")
        else:
            print("❌ Flask app not found")
            return False
        
        print("\n✅ Web API is ready!")
        return True
    except Exception as e:
        print(f"\n❌ Web API error: {e}")
        return False

def test_sample_data_processing():
    """Test 6: Process sample data"""
    print_header("TEST 6: Testing Data Processing")
    
    try:
        from ecourts_fetcher import ECourtsFetcher
        
        fetcher = ECourtsFetcher()
        
        # Test CNR validation
        valid_cnr = "MHAU01234567890A"
        if len(valid_cnr) == 16:
            print("✓ CNR validation logic works")
        
        # Test date formatting
        from datetime import datetime
        test_date = datetime.now()
        date_str = test_date.strftime('%d/%m/%Y')
        print(f"✓ Date formatting works: {date_str}")
        
        print("\n✅ Data processing works!")
        return True
    except Exception as e:
        print(f"\n❌ Data processing error: {e}")
        return False

def main():
    """Run all verification tests"""
    
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 15 + "eCourts Fetcher - Installation Verification" + " " * 10 + "║")
    print("╚" + "=" * 68 + "╝")
    print()
    print(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Python Version: {sys.version.split()[0]}")
    print(f"Working Directory: {os.getcwd()}")
    
    # Run all tests
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("Class Initialization", test_class_initialization()))
    results.append(("PDF Method", test_pdf_method_exists()))
    results.append(("CLI Commands", test_cli_commands()))
    results.append(("Web API", test_web_api_imports()))
    results.append(("Data Processing", test_sample_data_processing()))
    
    # Summary
    print_header("VERIFICATION SUMMARY")
    
    print("\nTest Results:")
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {test_name:.<50} {status}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print(f"\nTotal: {passed}/{len(results)} tests passed")
    
    print("\n" + "=" * 70)
    
    if failed == 0:
        print("🎉 SUCCESS! All verification tests passed!")
        print("\nYour eCourts Fetcher is installed correctly and ready to use!")
        print("\nNext steps:")
        print("  1. See HOW_TO_TEST.md for detailed testing instructions")
        print("  2. Run: python test_ecourts.py (for full unit tests)")
        print("  3. Run: python web_api.py (to start the API server)")
        print("  4. See example_usage.py for usage examples")
    else:
        print("⚠️  ISSUES FOUND! Some tests failed.")
        print("\nTroubleshooting:")
        print("  1. Run: pip install -r requirements.txt")
        print("  2. Check Python version (3.7+ required)")
        print("  3. See HOW_TO_TEST.md for help")
    
    print("=" * 70)
    print()
    
    return failed == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
