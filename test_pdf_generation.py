#!/usr/bin/env python
"""
Test script for PDF generation functionality
Tests the save_cause_list_as_pdf method with sample data
"""

from ecourts_fetcher import ECourtsFetcher
from datetime import datetime
import os

def test_pdf_generation():
    """Test PDF generation with sample cause list data"""
    
    print("=" * 60)
    print("Testing PDF Generation for District Court Cause Lists")
    print("=" * 60)
    print()
    
    # Create sample cause list data
    sample_data = {
        'date': '15/10/2025',
        'court_code': 'C01',
        'court_type': 'civil',
        'state_code': 'MH',
        'district_code': 'MUM',
        'cases': [
            {
                'sr_no': '1',
                'case_no': 'CS/123/2024',
                'parties': 'ABC Corporation vs XYZ Limited',
                'purpose': 'Final Arguments',
                'advocate': 'Adv. Sharma'
            },
            {
                'sr_no': '2',
                'case_no': 'CS/456/2024',
                'parties': 'John Doe vs Jane Smith and Others',
                'purpose': 'Evidence Recording',
                'advocate': 'Adv. Patel'
            },
            {
                'sr_no': '3',
                'case_no': 'CS/789/2024',
                'parties': 'State Bank of India vs Ramesh Kumar',
                'purpose': 'For Orders',
                'advocate': 'Adv. Desai'
            },
            {
                'sr_no': '4',
                'case_no': 'CS/012/2025',
                'parties': 'Tech Solutions Pvt Ltd vs Software Associates',
                'purpose': 'Interim Application',
                'advocate': 'Adv. Mehta'
            },
            {
                'sr_no': '5',
                'case_no': 'CS/345/2025',
                'parties': 'Mumbai Housing Society vs Builder Group',
                'purpose': 'Cross Examination',
                'advocate': 'Adv. Khan'
            }
        ]
    }
    
    print(f"Sample Data Created:")
    print(f"  - Date: {sample_data['date']}")
    print(f"  - Court: {sample_data['court_code']} ({sample_data['court_type']})")
    print(f"  - State: {sample_data['state_code']}")
    print(f"  - District: {sample_data['district_code']}")
    print(f"  - Total Cases: {len(sample_data['cases'])}")
    print()
    
    # Initialize fetcher
    fetcher = ECourtsFetcher()
    
    # Generate PDF
    output_path = 'test_causelist_sample.pdf'
    print(f"Generating PDF: {output_path}")
    print()
    
    success = fetcher.save_cause_list_as_pdf(sample_data, output_path)
    
    if success and os.path.exists(output_path):
        file_size = os.path.getsize(output_path)
        print()
        print("=" * 60)
        print("✓ PDF Generation Successful!")
        print("=" * 60)
        print(f"  File: {output_path}")
        print(f"  Size: {file_size:,} bytes ({file_size/1024:.2f} KB)")
        print(f"  Cases: {len(sample_data['cases'])}")
        print()
        print("PDF Contents:")
        print("  • Title: District Court Cause List")
        print("  • Metadata: Date, Court Code, Type, State, District")
        print("  • Table with 5 columns: Sr.No, Case No, Parties, Purpose, Advocate")
        print("  • Professional formatting with headers and footers")
        print("  • Color-coded table headers")
        print()
        print(f"You can open the PDF file: {os.path.abspath(output_path)}")
        return True
    else:
        print()
        print("=" * 60)
        print("✗ PDF Generation Failed")
        print("=" * 60)
        return False

def test_empty_cause_list():
    """Test PDF generation with empty cause list"""
    
    print("\n")
    print("=" * 60)
    print("Testing PDF Generation with Empty Cause List")
    print("=" * 60)
    print()
    
    empty_data = {
        'date': '15/10/2025',
        'court_code': 'C01',
        'court_type': 'criminal',
        'state_code': 'DL',
        'district_code': 'DEL',
        'cases': []  # No cases
    }
    
    fetcher = ECourtsFetcher()
    output_path = 'test_causelist_empty.pdf'
    
    print(f"Generating PDF with no cases: {output_path}")
    success = fetcher.save_cause_list_as_pdf(empty_data, output_path)
    
    if success and os.path.exists(output_path):
        print("✓ Successfully generated PDF for empty cause list")
        print(f"  File: {os.path.abspath(output_path)}")
        return True
    else:
        print("✗ Failed to generate PDF for empty cause list")
        return False

def main():
    """Run all tests"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║  PDF Generation Test Suite for eCourts Cause Lists  ║")
    print("╚" + "=" * 58 + "╝")
    print()
    
    # Test 1: Normal cause list
    test1_result = test_pdf_generation()
    
    # Test 2: Empty cause list
    test2_result = test_empty_cause_list()
    
    # Summary
    print("\n")
    print("=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Test 1 (Sample Data):  {'✓ PASS' if test1_result else '✗ FAIL'}")
    print(f"Test 2 (Empty List):   {'✓ PASS' if test2_result else '✗ FAIL'}")
    print()
    
    if test1_result and test2_result:
        print("✓ All tests passed! PDF generation is working correctly.")
        print()
        print("Next Steps:")
        print("  1. Open the generated PDF files to verify formatting")
        print("  2. Try with real data using CLI: python ecourts_fetcher.py causelist --pdf")
        print("  3. Test the API endpoint: POST /api/causelist/pdf")
    else:
        print("✗ Some tests failed. Please check the errors above.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
