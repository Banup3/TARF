#!/usr/bin/env python
"""
Example: How to scrape district court cause lists and save as PDF

This example demonstrates:
1. Fetching cause list from district courts
2. Saving the cause list as a formatted PDF file
3. Using both CLI and programmatic approaches
"""

from ecourts_fetcher import ECourtsFetcher
from datetime import datetime

def example_1_cli_usage():
    """
    Example 1: Using CLI to download cause list as PDF
    
    Command line usage:
    """
    print("=" * 70)
    print("EXAMPLE 1: CLI Usage")
    print("=" * 70)
    print()
    print("To download district court cause list as PDF using CLI:")
    print()
    print("python ecourts_fetcher.py causelist \\")
    print("  --state MH \\")
    print("  --district MUM \\")
    print("  --court C01 \\")
    print("  --date 15/10/2025 \\")
    print("  --court-type civil \\")
    print("  --captcha ABC123 \\")
    print("  --pdf causelist_mumbai.pdf")
    print()
    print("This will:")
    print("  1. Scrape the cause list from Mumbai District Court")
    print("  2. Generate a formatted PDF with all case details")
    print("  3. Save it as 'causelist_mumbai.pdf'")
    print()

def example_2_programmatic_usage():
    """
    Example 2: Using Python code to download and save as PDF
    """
    print("=" * 70)
    print("EXAMPLE 2: Programmatic Usage")
    print("=" * 70)
    print()
    print("Python code to scrape and save as PDF:")
    print()
    
    code = '''
from ecourts_fetcher import ECourtsFetcher
from datetime import datetime

# Initialize fetcher
fetcher = ECourtsFetcher(state_code='MH', district_code='MUM')

# Get cause list (requires CAPTCHA)
cause_list = fetcher.get_cause_list(
    state_code='MH',
    district_code='MUM',
    court_code='C01',
    date=datetime.now(),
    court_type='civil',
    captcha='ABC123'  # Get from eCourts website
)

if cause_list:
    # Add required metadata
    cause_list['state_code'] = 'MH'
    cause_list['district_code'] = 'MUM'
    
    # Save as PDF
    fetcher.save_cause_list_as_pdf(
        cause_list_data=cause_list,
        output_path='district_court_causelist.pdf'
    )
    print(f"PDF saved with {len(cause_list['cases'])} cases")
'''
    
    print(code)
    print()

def example_3_web_api_usage():
    """
    Example 3: Using Web API to download PDF
    """
    print("=" * 70)
    print("EXAMPLE 3: Web API Usage")
    print("=" * 70)
    print()
    print("Using REST API to download cause list as PDF:")
    print()
    print("1. Start the API server:")
    print("   python web_api.py")
    print()
    print("2. Make a POST request to download PDF:")
    print()
    
    curl_example = '''
curl -X POST http://localhost:5000/api/causelist/pdf \\
  -H "Content-Type: application/json" \\
  -d '{
    "state_code": "MH",
    "district_code": "MUM",
    "court_code": "C01",
    "date": "15/10/2025",
    "court_type": "civil",
    "captcha": "ABC123"
  }' \\
  --output causelist.pdf
'''
    
    print(curl_example)
    print()
    print("This will download: causelist_MH_MUM_20251015.pdf")
    print()

def example_4_python_requests():
    """
    Example 4: Using Python requests library with the API
    """
    print("=" * 70)
    print("EXAMPLE 4: Python Requests with API")
    print("=" * 70)
    print()
    print("Python code to call the API and download PDF:")
    print()
    
    code = '''
import requests

# API endpoint
url = "http://localhost:5000/api/causelist/pdf"

# Request data
data = {
    "state_code": "MH",
    "district_code": "MUM",
    "court_code": "C01",
    "date": "15/10/2025",
    "court_type": "civil",
    "captcha": "ABC123"
}

# Make request
response = requests.post(url, json=data)

# Save PDF
if response.status_code == 200:
    with open('causelist.pdf', 'wb') as f:
        f.write(response.content)
    print("PDF downloaded successfully!")
else:
    print(f"Error: {response.json()}")
'''
    
    print(code)
    print()

def example_5_pdf_features():
    """
    Example 5: PDF Features
    """
    print("=" * 70)
    print("PDF FEATURES")
    print("=" * 70)
    print()
    print("The generated PDF includes:")
    print("  ✓ Professional formatting with headers and footers")
    print("  ✓ Court metadata (date, court code, type, state, district)")
    print("  ✓ Formatted table with all case details:")
    print("    - Serial Number")
    print("    - Case Number")
    print("    - Party Names")
    print("    - Purpose/Reason for listing")
    print("    - Advocate Names")
    print("  ✓ Color-coded headers (blue background)")
    print("  ✓ Alternating row colors for readability")
    print("  ✓ Timestamp of generation")
    print("  ✓ Total case count")
    print("  ✓ Disclaimer footer")
    print()
    print("PDF Size: A4 format, optimized for printing")
    print()

def main():
    """Run all examples"""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 10 + "eCourts District Court PDF Scraper Examples" + " " * 15 + "║")
    print("╚" + "=" * 68 + "╝")
    print()
    
    example_1_cli_usage()
    input("Press Enter to continue...")
    print("\n")
    
    example_2_programmatic_usage()
    input("Press Enter to continue...")
    print("\n")
    
    example_3_web_api_usage()
    input("Press Enter to continue...")
    print("\n")
    
    example_4_python_requests()
    input("Press Enter to continue...")
    print("\n")
    
    example_5_pdf_features()
    
    print("=" * 70)
    print("IMPORTANT NOTES")
    print("=" * 70)
    print()
    print("1. CAPTCHA Requirement:")
    print("   - eCourts requires CAPTCHA for cause list downloads")
    print("   - Visit the website to get the current CAPTCHA")
    print("   - Provide it using the --captcha option or in API request")
    print()
    print("2. Court Codes:")
    print("   - You need to know the specific court code (e.g., C01, C02)")
    print("   - Check the eCourts website for valid court codes")
    print()
    print("3. Date Format:")
    print("   - Always use DD/MM/YYYY format")
    print("   - Default is today's date if not specified")
    print()
    print("4. Output Location:")
    print("   - PDFs are saved to the specified path")
    print("   - Directory is created automatically if it doesn't exist")
    print()
    print("=" * 70)
    print("\nFor more information, see README.md")
    print()

if __name__ == "__main__":
    main()
