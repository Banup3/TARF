"""
Example usage of the eCourts Fetcher API

This script demonstrates how to use the ECourtsFetcher class programmatically
without using the command-line interface.
"""

from ecourts_fetcher import ECourtsFetcher
from datetime import datetime
import json

def example_search_by_cnr():
    """Example: Search for a case using CNR"""
    print("\n=== Example 1: Search by CNR ===")
    
    fetcher = ECourtsFetcher()
    
    # Replace with a valid CNR
    cnr = "MHAU019999992015"
    
    result = fetcher.search_by_cnr(cnr)
    
    if result:
        print(f"CNR: {result.get('cnr')}")
        print(f"Case Number: {result.get('case_number')}")
        print(f"Status: {result.get('status')}")
        print(f"Court: {result.get('court_name')}")
        print(f"Petitioner: {result.get('petitioner')}")
        print(f"Respondent: {result.get('respondent')}")
    else:
        print("Case not found or error occurred")

def example_check_listing():
    """Example: Check if a case is listed"""
    print("\n=== Example 2: Check Case Listing ===")
    
    fetcher = ECourtsFetcher()
    
    # Check by CNR
    cnr = "MHAU019999992015"
    result = fetcher.check_case_listing(cnr=cnr)
    
    if result:
        print(f"Status: {result['status']}")
        print(f"Case Identifier: {result['case_identifier']}")
        
        if result.get('listings'):
            print("\nListings found:")
            for listing in result['listings']:
                print(f"  - Date: {listing.get('date')}")
                print(f"    Serial No: {listing.get('serial_no')}")
                print(f"    Court: {listing.get('court_name')}")

def example_get_states():
    """Example: Get list of states"""
    print("\n=== Example 3: Get States List ===")
    
    fetcher = ECourtsFetcher()
    states = fetcher.get_states()
    
    if states:
        print(f"Found {len(states)} states:")
        for state in states[:5]:  # Show first 5
            print(f"  - {state['name']} ({state['code']})")
        print("  ...")
    else:
        print("Failed to fetch states")

def example_with_error_handling():
    """Example: Proper error handling"""
    print("\n=== Example 4: Error Handling ===")
    
    try:
        fetcher = ECourtsFetcher()
        
        # Try to search with an invalid CNR
        result = fetcher.search_by_cnr("INVALID")
        
        if result:
            print("Case found")
        else:
            print("Case not found - this is expected for invalid CNR")
            
    except Exception as e:
        print(f"Error occurred: {e}")

def example_save_to_file():
    """Example: Save results to a file"""
    print("\n=== Example 5: Save Results to File ===")
    
    fetcher = ECourtsFetcher()
    cnr = "MHAU019999992015"
    
    result = fetcher.search_by_cnr(cnr)
    
    if result:
        # Save to JSON file
        filename = f"case_{cnr}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"Results saved to {filename}")

def example_batch_processing():
    """Example: Process multiple cases"""
    print("\n=== Example 6: Batch Processing ===")
    
    fetcher = ECourtsFetcher()
    
    # List of CNRs to process
    cnr_list = [
        "MHAU019999992015",
        "DLHC010000012024",
        # Add more CNRs as needed
    ]
    
    results = []
    
    for cnr in cnr_list:
        print(f"Processing {cnr}...")
        result = fetcher.search_by_cnr(cnr)
        if result:
            results.append(result)
    
    print(f"\nProcessed {len(results)} cases successfully")
    
    # Save all results
    if results:
        with open('batch_results.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print("Batch results saved to batch_results.json")

def main():
    """Run all examples"""
    print("=" * 60)
    print("eCourts Fetcher - Example Usage")
    print("=" * 60)
    
    # Note: These examples will actually try to connect to the eCourts website
    # Make sure you have internet connection
    
    # Uncomment the examples you want to run:
    
    # example_search_by_cnr()
    # example_check_listing()
    # example_get_states()
    # example_with_error_handling()
    # example_save_to_file()
    # example_batch_processing()
    
    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60)
    print("\nNote: Uncomment the example functions in main() to run them.")
    print("Make sure to use valid CNR numbers for actual testing.")

if __name__ == "__main__":
    main()
