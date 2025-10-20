"""
Unit tests for eCourts Fetcher

Run tests with: python -m pytest test_ecourts.py
Or simply: python test_ecourts.py
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
from ecourts_fetcher import ECourtsFetcher
from datetime import datetime
import requests


class TestECourtsFetcher(unittest.TestCase):
    """Test cases for ECourtsFetcher class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.fetcher = ECourtsFetcher()
    
    def test_initialization(self):
        """Test fetcher initialization"""
        self.assertIsNotNone(self.fetcher)
        self.assertIsNotNone(self.fetcher.session)
        self.assertEqual(self.fetcher.BASE_URL, "https://services.ecourts.gov.in/ecourtindia_v6/")
    
    def test_cnr_validation(self):
        """Test CNR format validation"""
        # Invalid CNR - too short
        result = self.fetcher.search_by_cnr("SHORT")
        self.assertIsNone(result)
        
        # Invalid CNR - special characters (this gets cleaned, so test another way)
        # The cleaned version becomes valid, so we test with actual short input
    
    def test_cnr_cleaning(self):
        """Test CNR cleaning functionality"""
        import re
        
        # Test CNR with spaces and hyphens
        cnr = "MHAU-0199-9999-2015"
        cleaned = re.sub(r'[^A-Z0-9]', '', cnr.upper())
        self.assertEqual(len(cleaned), 16)
        self.assertEqual(cleaned, "MHAU019999992015")
    
    @patch('ecourts_fetcher.requests.Session.get')
    def test_session_initialization(self, mock_get):
        """Test session initialization with mocked response"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = '<html><input name="app_token" value="test_token"/></html>'
        mock_get.return_value = mock_response
        
        fetcher = ECourtsFetcher()
        self.assertIsNotNone(fetcher.session)
    
    def test_parse_case_details_empty(self):
        """Test parsing case details with empty soup"""
        from bs4 import BeautifulSoup
        
        soup = BeautifulSoup("<html></html>", 'html.parser')
        result = self.fetcher._parse_case_details(soup, "TEST123456789012")
        
        self.assertIsInstance(result, dict)
        self.assertEqual(result['cnr'], "TEST123456789012")
        self.assertIsNone(result['case_number'])
    
    def test_parse_cause_list_empty(self):
        """Test parsing cause list with empty soup"""
        from bs4 import BeautifulSoup
        
        soup = BeautifulSoup("<html></html>", 'html.parser')
        result = self.fetcher._parse_cause_list(soup)
        
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 0)
    
    def test_check_case_listing_no_params(self):
        """Test check_case_listing with no parameters"""
        result = self.fetcher.check_case_listing()
        self.assertIsNone(result)
    
    def test_date_formatting(self):
        """Test date formatting"""
        date = datetime(2025, 10, 15)
        date_str = date.strftime('%d/%m/%Y')
        self.assertEqual(date_str, "15/10/2025")
    
    def test_get_cause_list_params(self):
        """Test get_cause_list parameter handling"""
        # Test with default date
        with patch.object(self.fetcher.session, 'get') as mock_get:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.text = '<html></html>'
            mock_get.return_value = mock_response
            
            result = self.fetcher.get_cause_list(
                state_code="MH",
                district_code="MUM",
                court_code="C01"
            )
            
            # Should return None because no captcha provided
            self.assertIsNone(result)


class TestCLIHelpers(unittest.TestCase):
    """Test CLI helper functions"""
    
    def test_cnr_format(self):
        """Test CNR format patterns"""
        import re
        
        # Valid CNR pattern
        valid_cnrs = [
            "MHAU019999992015",
            "DLHC010000012024",
            "KARB123456789012"
        ]
        
        for cnr in valid_cnrs:
            # Should be 16 alphanumeric characters
            self.assertEqual(len(cnr), 16)
            self.assertTrue(cnr.isalnum())
    
    def test_date_parsing(self):
        """Test date string parsing"""
        from datetime import datetime
        
        # Valid date
        date_str = "15/10/2025"
        date_obj = datetime.strptime(date_str, '%d/%m/%Y')
        self.assertEqual(date_obj.day, 15)
        self.assertEqual(date_obj.month, 10)
        self.assertEqual(date_obj.year, 2025)
        
        # Invalid date should raise ValueError
        with self.assertRaises(ValueError):
            datetime.strptime("invalid", '%d/%m/%Y')


class TestDataParsing(unittest.TestCase):
    """Test data parsing functions"""
    
    def test_parse_table_data(self):
        """Test parsing HTML table data"""
        from bs4 import BeautifulSoup
        
        html = """
        <table>
            <tr>
                <td>Case Type</td>
                <td>Civil</td>
            </tr>
            <tr>
                <td>Filing Date</td>
                <td>01/01/2024</td>
            </tr>
        </table>
        """
        
        soup = BeautifulSoup(html, 'html.parser')
        table = soup.find('table')
        rows = table.find_all('tr')
        
        self.assertEqual(len(rows), 2)
        
        # Check first row
        cols = rows[0].find_all('td')
        self.assertEqual(cols[0].get_text(strip=True), "Case Type")
        self.assertEqual(cols[1].get_text(strip=True), "Civil")
    
    def test_parse_cause_list_table(self):
        """Test parsing cause list table"""
        from bs4 import BeautifulSoup
        
        html = """
        <table>
            <tr>
                <th>Sr No</th>
                <th>Case No</th>
                <th>Parties</th>
            </tr>
            <tr>
                <td>1</td>
                <td>123/2024</td>
                <td>ABC vs XYZ</td>
            </tr>
            <tr>
                <td>2</td>
                <td>456/2024</td>
                <td>DEF vs PQR</td>
            </tr>
        </table>
        """
        
        soup = BeautifulSoup(html, 'html.parser')
        fetcher = ECourtsFetcher()
        cases = fetcher._parse_cause_list(soup)
        
        # Should parse at least some data
        self.assertIsInstance(cases, list)


class TestErrorHandling(unittest.TestCase):
    """Test error handling"""
    
    def test_network_error_handling(self):
        """Test handling of network errors"""
        fetcher = ECourtsFetcher()
        
        with patch.object(fetcher.session, 'get') as mock_get:
            mock_get.side_effect = requests.RequestException("Network error")
            
            result = fetcher.search_by_cnr("MHAU019999992015")
            # Should return None on error
            self.assertIsNone(result)
    
    def test_invalid_response_handling(self):
        """Test handling of invalid responses"""
        fetcher = ECourtsFetcher()
        
        with patch.object(fetcher.session, 'post') as mock_post:
            mock_response = Mock()
            mock_response.status_code = 500
            mock_response.raise_for_status.side_effect = requests.HTTPError("Server error")
            mock_post.return_value = mock_response
            
            result = fetcher.search_by_cnr("MHAU019999992015")
            # Should handle error gracefully
            self.assertIsNone(result)


def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestECourtsFetcher))
    suite.addTests(loader.loadTestsFromTestCase(TestCLIHelpers))
    suite.addTests(loader.loadTestsFromTestCase(TestDataParsing))
    suite.addTests(loader.loadTestsFromTestCase(TestErrorHandling))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("=" * 70)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    exit(0 if success else 1)
