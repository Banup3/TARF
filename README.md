# eCourts Case Listing Fetcher

A comprehensive Python tool to fetch and check case listings from the eCourts website (https://services.ecourts.gov.in/ecourtindia_v6/).

## Features

- ✅ Search cases by CNR (Case Number Record)
- ✅ Check if a case is listed today or tomorrow
- ✅ Download cause lists for specific dates and courts
- ✅ List available states
- ✅ Command-line interface with rich, colored output
- ✅ Save results to JSON files
- ✅ Support for both civil and criminal courts
- ✅ Robust error handling and validation
- 📋 Optional web API interface (bonus)

## Prerequisites

- Python 3.7+
- pip (Python package manager)
- Internet connection

## Installation

1. Clone this repository or download the source code:
   ```bash
   git clone <repository-url>
   cd TARF
   ```

2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### 1. Search Case by CNR

Search for detailed case information using the 16-character CNR number:

```bash
python ecourts_fetcher.py search --cnr "MHAU019999992015"
```

With output file:
```bash
python ecourts_fetcher.py search --cnr "MHAU019999992015" --output case_details.json
```

### 2. Check if Case is Listed (Today/Tomorrow)

Check if a case appears in today's or tomorrow's cause list:

```bash
python ecourts_fetcher.py check --cnr "MHAU019999992015"
```

Or using case number:
```bash
python ecourts_fetcher.py check --number "123/2024"
```

With output file:
```bash
python ecourts_fetcher.py check --cnr "MHAU019999992015" --output listing_check.json
```

### 3. Download Cause List

Download the entire cause list for a specific date and court:

**Note:** This requires CAPTCHA input from the eCourts website.

```bash
python ecourts_fetcher.py causelist \
  --state "Maharashtra" \
  --district "Mumbai" \
  --court "COURT_CODE" \
  --date "15/10/2025" \
  --court-type civil \
  --captcha "ABC123" \
  --output causelist.json
```

For today's cause list:
```bash
python ecourts_fetcher.py causelist \
  --state "Maharashtra" \
  --district "Mumbai" \
  --court "COURT_CODE" \
  --captcha "ABC123"
```

### 4. List Available States

Get a list of all available states:

```bash
python ecourts_fetcher.py states
```

### General Help

View all available commands:
```bash
python ecourts_fetcher.py --help
```

View help for a specific command:
```bash
python ecourts_fetcher.py search --help
python ecourts_fetcher.py check --help
python ecourts_fetcher.py causelist --help
```

## Command Reference

### `search` - Search by CNR
Search for case details using CNR number.

**Options:**
- `--cnr` (required): 16-character CNR number
- `--output`: Save results to JSON file

**Example:**
```bash
python ecourts_fetcher.py search --cnr MHAU019999992015 --output result.json
```

### `check` - Check Case Listing
Check if a case is listed today or tomorrow.

**Options:**
- `--cnr`: Case Number Record
- `--number`: Case number (alternative to CNR)
- `--output`: Save results to JSON file

**Example:**
```bash
python ecourts_fetcher.py check --cnr MHAU019999992015
```

### `causelist` - Download Cause List
Download the cause list for a specific date and court.

**Options:**
- `--state` (required): State code
- `--district` (required): District code
- `--court` (required): Court code
- `--date`: Date in DD/MM/YYYY format (default: today)
- `--court-type`: civil or criminal (default: civil)
- `--captcha`: CAPTCHA text (required)
- `--output`: Save results to JSON file

**Example:**
```bash
python ecourts_fetcher.py causelist --state MH --district MUM --court C01 --captcha ABC123
```

### `states` - List States
List all available states.

**Example:**
```bash
python ecourts_fetcher.py states
```

## Output Format

### Console Output
The tool provides rich, colored console output with:
- ✅ Success messages in green
- ❌ Error messages in red
- ⚠ Warnings in yellow
- 📊 Formatted tables for data display
- Loading spinners for long operations

### JSON Output
When using the `--output` option, results are saved in JSON format with proper Unicode support:

```json
{
  "cnr": "MHAU019999992015",
  "case_number": "123/2024",
  "filing_date": "01/01/2024",
  "status": "Active",
  "petitioner": "ABC Corp",
  "respondent": "XYZ Ltd",
  "court_name": "District Court Mumbai",
  "hearings": []
}
```

## Important Notes

### CAPTCHA Handling
The eCourts website requires CAPTCHA for certain operations (especially cause list downloads). This tool provides:
- Framework for CAPTCHA input via command-line
- Clear messages when CAPTCHA is required
- Suggestions for implementing automated CAPTCHA solving (OCR libraries)

To implement automated CAPTCHA solving, consider:
- **pytesseract** for OCR
- **opencv-python** for image processing
- **pillow** for image manipulation

### Rate Limiting
Please be respectful of the eCourts server:
- Don't make excessive requests
- Add delays between multiple requests
- Use caching when appropriate

### Data Accuracy
The cause list displayed may differ from the actual court cause list. For critical information, always verify with the court directly.

## Project Structure

```
TARF/
├── ecourts_fetcher.py    # Main script with CLI
├── requirements.txt       # Python dependencies
├── README.md             # This file
└── examples/             # Example usage scripts (optional)
```

## Error Handling

The tool includes comprehensive error handling for:
- Network connection issues
- Invalid CNR formats
- Missing required parameters
- CAPTCHA validation errors
- Parsing errors

## Troubleshooting

### "Invalid CNR format" error
- Ensure CNR is exactly 16 alphanumeric characters
- Remove any spaces or hyphens

### "CAPTCHA required" message
- Visit the eCourts website to get the current CAPTCHA
- Provide it using the `--captcha` option

### Connection timeout
- Check your internet connection
- The eCourts website might be temporarily unavailable
- Try again after a few minutes

## Future Enhancements

Potential improvements:
- [ ] Automated CAPTCHA solving using OCR
- [ ] Web interface for easier access
- [ ] REST API for integration
- [ ] Email notifications for case listings
- [ ] Batch processing for multiple cases
- [ ] PDF download support
- [ ] Historical data tracking

## Compliance & Legal

This tool is for **educational and research purposes only**. Users must:
- Comply with eCourts terms of service
- Respect rate limits and server resources
- Not use for commercial purposes without permission
- Verify critical information through official channels

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing issues for solutions
- Refer to the eCourts website documentation

## Acknowledgments

- Built with [Click](https://click.palletsprojects.com/) for CLI
- [Rich](https://rich.readthedocs.io/) for beautiful terminal output
- [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/) for HTML parsing
- [Requests](https://requests.readthedocs.io/) for HTTP requests

---

**Version:** 0.1.0  
**Last Updated:** October 2025
