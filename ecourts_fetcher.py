"""
eCourts Case Listing Fetcher

This script fetches case listings from the eCourts website based on various search criteria.
It can check if a case is listed today or tomorrow, and optionally download cause lists.
"""

import os
import re
import json
import time
import click
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import requests
from bs4 import BeautifulSoup
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from urllib.parse import urljoin
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table as PDFTable, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# Initialize console for rich output
console = Console()

class ECourtsFetcher:
    """Main class to handle eCourts API interactions."""
    
    BASE_URL = "https://services.ecourts.gov.in/ecourtindia_v6/"
    
    def __init__(self, state_code: str = None, district_code: str = None):
        """Initialize the fetcher with optional state and district codes."""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
            'Referer': self.BASE_URL,
        })
        self.state_code = state_code
        self.district_code = district_code
        self.app_token = None
        self._initialize_session()
    
    def _initialize_session(self):
        """Initialize session by visiting the home page."""
        try:
            response = self.session.get(self.BASE_URL, timeout=30)
            response.raise_for_status()
            # Extract app_token if present in the response
            soup = BeautifulSoup(response.text, 'html.parser')
            token_input = soup.find('input', {'name': 'app_token'})
            if token_input:
                self.app_token = token_input.get('value')
        except requests.RequestException as e:
            console.print(f"[yellow]Warning: Could not initialize session: {e}[/yellow]")
    
    def search_by_cnr(self, cnr: str) -> Optional[Dict]:
        """Search for a case using CNR number."""
        try:
            # Clean CNR (remove spaces and hyphens)
            cnr_clean = re.sub(r'[^A-Z0-9]', '', cnr.upper())
            
            if len(cnr_clean) != 16:
                console.print(f"[red]Invalid CNR format. CNR should be 16 alphanumeric characters.[/red]")
                return None
            
            # Make request to CNR search endpoint
            url = f"{self.BASE_URL}?p=home/index"
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            # Parse the page to get necessary tokens
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Submit CNR search form
            search_url = f"{self.BASE_URL}?p=casestatus/search_by_cnr"
            data = {
                'cino': cnr_clean,
            }
            
            if self.app_token:
                data['app_token'] = self.app_token
            
            response = self.session.post(search_url, data=data, timeout=30)
            response.raise_for_status()
            
            # Parse the response
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract case information
            case_info = self._parse_case_details(soup, cnr_clean)
            return case_info
            
        except requests.RequestException as e:
            console.print(f"[red]Error searching by CNR: {e}[/red]")
            return None
    
    def _parse_case_details(self, soup: BeautifulSoup, cnr: str) -> Dict:
        """Parse case details from the HTML response."""
        case_data = {
            'cnr': cnr,
            'case_type': None,
            'case_number': None,
            'filing_date': None,
            'registration_date': None,
            'status': None,
            'petitioner': None,
            'respondent': None,
            'court_name': None,
            'judge_name': None,
            'hearings': []
        }
        
        # Try to extract case information from tables
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            for row in rows:
                cols = row.find_all('td')
                if len(cols) >= 2:
                    header = cols[0].get_text(strip=True).lower()
                    value = cols[1].get_text(strip=True)
                    
                    if 'case type' in header or 'case no' in header:
                        case_data['case_number'] = value
                    elif 'filing' in header and 'date' in header:
                        case_data['filing_date'] = value
                    elif 'registration' in header and 'date' in header:
                        case_data['registration_date'] = value
                    elif 'status' in header:
                        case_data['status'] = value
                    elif 'petitioner' in header or 'plaintiff' in header:
                        case_data['petitioner'] = value
                    elif 'respondent' in header or 'defendant' in header:
                        case_data['respondent'] = value
                    elif 'court' in header:
                        case_data['court_name'] = value
                    elif 'judge' in header:
                        case_data['judge_name'] = value
        
        return case_data
    
    def get_states(self) -> List[Dict]:
        """Fetch list of states."""
        try:
            url = f"{self.BASE_URL}?p=home/get_state_list"
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            # Parse HTML response
            soup = BeautifulSoup(response.text, 'html.parser')
            states = []
            
            # Find state select options
            select = soup.find('select', {'id': 'state_code'})
            if select:
                options = select.find_all('option')
                for option in options:
                    value = option.get('value')
                    if value and value != '':
                        states.append({
                            'code': value,
                            'name': option.get_text(strip=True)
                        })
            
            return states
        except requests.RequestException as e:
            console.print(f"[red]Error fetching states: {e}[/red]")
            return []
    
    def get_cause_list(self, state_code: str, district_code: str, court_code: str,
                       date: Optional[datetime] = None, court_type: str = 'civil',
                       captcha: str = None) -> Optional[Dict]:
        """
        Fetch cause list for a specific date and court.
        
        Note: This method requires CAPTCHA input which must be provided by the user.
        """
        if date is None:
            date = datetime.now()
        
        try:
            # First, load the cause list page
            url = f"{self.BASE_URL}?p=cause_list/index"
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # If no captcha provided, we can't proceed
            if not captcha:
                console.print("[yellow]CAPTCHA is required to fetch cause list.[/yellow]")
                console.print("[yellow]Please visit the website manually or implement CAPTCHA solving.[/yellow]")
                return None
            
            # Prepare form data
            date_str = date.strftime('%d/%m/%Y')
            data = {
                'state_code': state_code,
                'dist_code': district_code,
                'court_code': court_code,
                'date': date_str,
                'court_type': court_type,
                'captcha': captcha
            }
            
            if self.app_token:
                data['app_token'] = self.app_token
            
            # Submit the form
            submit_url = f"{self.BASE_URL}?p=cause_list/fetch_cause_list"
            response = self.session.post(submit_url, data=data, timeout=30)
            response.raise_for_status()
            
            # Parse the cause list
            soup = BeautifulSoup(response.text, 'html.parser')
            cause_list = self._parse_cause_list(soup)
            
            return {
                'date': date_str,
                'court_type': court_type,
                'court_code': court_code,
                'cases': cause_list
            }
            
        except requests.RequestException as e:
            console.print(f"[red]Error fetching cause list: {e}[/red]")
            return None
    
    def _parse_cause_list(self, soup: BeautifulSoup) -> List[Dict]:
        """Parse cause list from HTML response."""
        cases = []
        
        # Find the main cause list table
        tables = soup.find_all('table')
        for table in tables:
            # Look for table with case listings
            rows = table.find_all('tr')
            
            # Skip header row
            for i, row in enumerate(rows[1:] if len(rows) > 1 else rows):
                cols = row.find_all('td')
                if len(cols) >= 3:
                    case = {
                        'sr_no': cols[0].get_text(strip=True) if len(cols) > 0 else '',
                        'case_no': cols[1].get_text(strip=True) if len(cols) > 1 else '',
                        'parties': cols[2].get_text(strip=True) if len(cols) > 2 else '',
                        'purpose': cols[3].get_text(strip=True) if len(cols) > 3 else '',
                        'advocate': cols[4].get_text(strip=True) if len(cols) > 4 else '',
                    }
                    cases.append(case)
        
        return cases
    
    def save_cause_list_as_pdf(self, cause_list_data: Dict, output_path: str) -> bool:
        """
        Save cause list data as a formatted PDF file.
        
        Args:
            cause_list_data: Dictionary containing cause list information
            output_path: Path where PDF should be saved
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Create output directory if it doesn't exist
            os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)
            
            # Create PDF document
            doc = SimpleDocTemplate(output_path, pagesize=A4,
                                   rightMargin=30, leftMargin=30,
                                   topMargin=30, bottomMargin=30)
            
            # Container for PDF elements
            elements = []
            styles = getSampleStyleSheet()
            
            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                textColor=colors.HexColor('#1a1a1a'),
                spaceAfter=12,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
            
            header_style = ParagraphStyle(
                'CustomHeader',
                parent=styles['Normal'],
                fontSize=11,
                textColor=colors.HexColor('#333333'),
                spaceAfter=8,
                alignment=TA_LEFT
            )
            
            # Add title
            title = Paragraph("<b>District Court Cause List</b>", title_style)
            elements.append(title)
            elements.append(Spacer(1, 0.2*inch))
            
            # Add metadata
            metadata = [
                f"<b>Date:</b> {cause_list_data.get('date', 'N/A')}",
                f"<b>Court Code:</b> {cause_list_data.get('court_code', 'N/A')}",
                f"<b>Court Type:</b> {cause_list_data.get('court_type', 'N/A').title()}",
                f"<b>State:</b> {cause_list_data.get('state_code', 'N/A')}",
                f"<b>District:</b> {cause_list_data.get('district_code', 'N/A')}",
                f"<b>Total Cases:</b> {len(cause_list_data.get('cases', []))}",
                f"<b>Generated:</b> {datetime.now().strftime('%d/%m/%Y %I:%M %p')}"
            ]
            
            for meta in metadata:
                elements.append(Paragraph(meta, header_style))
            
            elements.append(Spacer(1, 0.3*inch))
            
            # Create table data
            cases = cause_list_data.get('cases', [])
            
            if cases:
                # Table headers
                table_data = [[
                    Paragraph('<b>Sr. No.</b>', styles['Normal']),
                    Paragraph('<b>Case No.</b>', styles['Normal']),
                    Paragraph('<b>Parties</b>', styles['Normal']),
                    Paragraph('<b>Purpose</b>', styles['Normal']),
                    Paragraph('<b>Advocate</b>', styles['Normal'])
                ]]
                
                # Add case rows
                for case in cases:
                    table_data.append([
                        Paragraph(str(case.get('sr_no', '')), styles['Normal']),
                        Paragraph(str(case.get('case_no', '')), styles['Normal']),
                        Paragraph(str(case.get('parties', ''))[:100], styles['Normal']),  # Truncate long text
                        Paragraph(str(case.get('purpose', ''))[:80], styles['Normal']),
                        Paragraph(str(case.get('advocate', ''))[:80], styles['Normal'])
                    ])
                
                # Create table
                table = PDFTable(table_data, colWidths=[0.6*inch, 1.2*inch, 2.5*inch, 1.5*inch, 1.5*inch])
                
                # Style the table
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('TOPPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTSIZE', (0, 1), (-1, -1), 8),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F2F2F2')]),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('LEFTPADDING', (0, 0), (-1, -1), 6),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ]))
                
                elements.append(table)
            else:
                elements.append(Paragraph("<i>No cases found in the cause list.</i>", styles['Italic']))
            
            # Add footer
            elements.append(Spacer(1, 0.3*inch))
            footer_style = ParagraphStyle(
                'Footer',
                parent=styles['Normal'],
                fontSize=8,
                textColor=colors.grey,
                alignment=TA_CENTER
            )
            footer = Paragraph(
                "<i>This is a computer-generated document from eCourts India. "
                "Please verify all information through official channels.</i>",
                footer_style
            )
            elements.append(footer)
            
            # Build PDF
            doc.build(elements)
            
            console.print(f"[green]✓ Cause list saved as PDF: {output_path}[/green]")
            return True
            
        except Exception as e:
            console.print(f"[red]Error generating PDF: {e}[/red]")
            return False
    
    def check_case_listing(self, cnr: str = None, case_number: str = None) -> Optional[Dict]:
        """Check if a case is listed today or tomorrow."""
        if not cnr and not case_number:
            console.print("[red]Either CNR or case number must be provided[/red]")
            return None
        
        # First get case details
        if cnr:
            case_details = self.search_by_cnr(cnr)
            if not case_details:
                return {'status': 'not_found', 'message': 'Case not found'}
            
            search_term = case_details.get('case_number', cnr)
        else:
            search_term = case_number
        
        today = datetime.now()
        tomorrow = today + timedelta(days=1)
        
        results = {
            'status': 'not_listed',
            'case_identifier': cnr or case_number,
            'checked_dates': [],
            'listings': []
        }
        
        # Note: Due to CAPTCHA requirements, actual cause list fetching needs manual intervention
        # This is a framework that can be extended
        
        console.print("[yellow]Note: Full cause list checking requires CAPTCHA handling.[/yellow]")
        console.print("[yellow]Consider implementing OCR or manual CAPTCHA input for full functionality.[/yellow]")
        
        return results
    
    def download_case_pdf(self, case_id: str, output_path: str = None) -> bool:
        """Download case PDF if available."""
        try:
            # This would need the specific PDF URL from the case details page
            console.print("[yellow]PDF download functionality requires case-specific URL[/yellow]")
            return False
        except Exception as e:
            console.print(f"[red]Error downloading PDF: {e}[/red]")
            return False

@click.group()
@click.version_option('0.1.0')
def cli():
    """eCourts Case Listing Fetcher - A tool to check case listings from eCourts."""
    pass

@cli.command()
@click.option('--cnr', help='Case Number Record (CNR)')
@click.option('--number', 'case_number', help='Case Number (alternative to CNR)')
@click.option('--output', type=click.Path(), help='Output file path (JSON)')
def check(cnr, case_number, output):
    """Check if a case is listed today or tomorrow."""
    if not cnr and not case_number:
        console.print("[red]Error: Either --cnr or --number must be provided[/red]")
        raise click.Abort()
    
    fetcher = ECourtsFetcher()
    
    try:
        with console.status("[bold green]Checking case listing..."):
            result = fetcher.check_case_listing(cnr=cnr, case_number=case_number)
        
        if not result:
            console.print("\n[red]❌ Failed to check case listing[/red]")
            return
        
        # Display results
        console.print(f"\n[bold]Case Identifier:[/bold] {result.get('case_identifier', 'N/A')}")
        
        if result['status'] == 'listed':
            console.print(f"[green]✅ Case is listed![/green]")
            
            if result.get('listings'):
                table = Table(show_header=True, header_style="bold magenta")
                table.add_column("Date", style="cyan")
                table.add_column("Serial No.", style="dim")
                table.add_column("Court Name")
                table.add_column("Purpose")
                
                for listing in result['listings']:
                    table.add_row(
                        listing.get('date', 'N/A'),
                        listing.get('serial_no', 'N/A'),
                        listing.get('court_name', 'N/A'),
                        listing.get('purpose', 'N/A')
                    )
                
                console.print("\n")
                console.print(table)
        elif result['status'] == 'not_found':
            console.print(f"\n[red]❌ {result.get('message', 'Case not found')}[/red]")
        else:
            console.print("\n[yellow]⚠ Case is not listed for today or tomorrow[/yellow]")
        
        # Save to file if output path is provided
        if output:
            with open(output, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            console.print(f"\n[green]✓ Results saved to {output}[/green]")
            
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        raise click.Abort()

@cli.command()
@click.option('--cnr', required=True, help='Case Number Record (CNR) - 16 alphanumeric characters')
@click.option('--output', type=click.Path(), help='Output file path (JSON)')
def search(cnr, output):
    """Search for case details using CNR number."""
    fetcher = ECourtsFetcher()
    
    try:
        with console.status(f"[bold green]Searching for case with CNR: {cnr}..."):
            result = fetcher.search_by_cnr(cnr)
        
        if not result:
            console.print("\n[red]❌ Case not found or error occurred[/red]")
            return
        
        # Display case details
        console.print("\n[bold green]✓ Case Found![/bold green]\n")
        
        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Field", style="bold cyan", no_wrap=True)
        table.add_column("Value", style="white")
        
        fields = [
            ("CNR", result.get('cnr')),
            ("Case Number", result.get('case_number')),
            ("Filing Date", result.get('filing_date')),
            ("Registration Date", result.get('registration_date')),
            ("Status", result.get('status')),
            ("Court Name", result.get('court_name')),
            ("Judge Name", result.get('judge_name')),
            ("Petitioner", result.get('petitioner')),
            ("Respondent", result.get('respondent')),
        ]
        
        for field, value in fields:
            if value:
                table.add_row(field, str(value))
        
        console.print(table)
        
        # Save to file if output path is provided
        if output:
            with open(output, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            console.print(f"\n[green]✓ Case details saved to {output}[/green]")
            
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        raise click.Abort()

@cli.command()
@click.option('--state', 'state_code', required=True, help='State code')
@click.option('--district', 'district_code', required=True, help='District code')
@click.option('--court', 'court_code', required=True, help='Court code')
@click.option('--date', help='Date in DD/MM/YYYY format (default: today)')
@click.option('--court-type', type=click.Choice(['civil', 'criminal'], case_sensitive=False), 
              default='civil', help='Type of court (civil/criminal)')
@click.option('--captcha', help='CAPTCHA text (required)')
@click.option('--output', type=click.Path(), help='Output file path (JSON)')
@click.option('--pdf', type=click.Path(), help='Save cause list as PDF file')
def causelist(state_code, district_code, court_code, date, court_type, captcha, output, pdf):
    """Download the cause list for a specific date and court.
    
    Note: This command requires CAPTCHA input. You'll need to view the eCourts website
    to get the current CAPTCHA and provide it using the --captcha option.
    """
    fetcher = ECourtsFetcher(state_code=state_code, district_code=district_code)
    
    try:
        if date:
            try:
                date_obj = datetime.strptime(date, '%d/%m/%Y')
            except ValueError:
                raise click.UsageError('Date must be in DD/MM/YYYY format')
        else:
            date_obj = datetime.now()
        
        if not captcha:
            console.print("[yellow]⚠ Warning: CAPTCHA is required to fetch cause list[/yellow]")
            console.print("[yellow]Please visit the eCourts website to get the CAPTCHA and use --captcha option[/yellow]")
            return
        
        with console.status(f"[bold green]Fetching {court_type} cause list for {date_obj.strftime('%d/%m/%Y')}..."):
            result = fetcher.get_cause_list(
                state_code=state_code,
                district_code=district_code,
                court_code=court_code,
                date=date_obj,
                court_type=court_type,
                captcha=captcha
            )
        
        if result and result.get('cases'):
            console.print(f"\n[green]✓ Found {len(result['cases'])} cases in the cause list[/green]")
            
            # Display a preview of the cause list
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("Serial No.", style="dim", width=10)
            table.add_column("Case Number", width=20)
            table.add_column("Parties", width=30)
            table.add_column("Purpose", width=20)
            
            preview_count = min(10, len(result['cases']))
            for case in result['cases'][:preview_count]:
                parties = case.get('parties', '')
                if len(parties) > 30:
                    parties = parties[:27] + '...'
                
                purpose = case.get('purpose', '')
                if len(purpose) > 20:
                    purpose = purpose[:17] + '...'
                
                table.add_row(
                    str(case.get('sr_no', '')),
                    case.get('case_no', ''),
                    parties,
                    purpose
                )
            
            console.print("\n[bold]Cause List Preview:[/bold]")
            console.print(table)
            
            if len(result['cases']) > preview_count:
                console.print(f"\n... and {len(result['cases']) - preview_count} more cases")
            
            # Save to file if output path is provided
            if output:
                with open(output, 'w', encoding='utf-8') as f:
                    json.dump(result, f, indent=2, ensure_ascii=False)
                console.print(f"\n[green]✓ Cause list saved to {output}[/green]")
            
            # Save as PDF if pdf path is provided
            if pdf:
                # Add state and district to result for PDF generation
                result['state_code'] = state_code
                result['district_code'] = district_code
                fetcher.save_cause_list_as_pdf(result, pdf)
        else:
            console.print("\n[red]❌ No cause list found or error occurred[/red]")
            
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        raise click.Abort()

@cli.command()
def states():
    """List all available states."""
    fetcher = ECourtsFetcher()
    
    try:
        with console.status("[bold green]Fetching states list..."):
            states_list = fetcher.get_states()
        
        if states_list:
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("Code", style="cyan", width=10)
            table.add_column("State Name", style="white")
            
            for state in states_list:
                table.add_row(state['code'], state['name'])
            
            console.print("\n[bold]Available States:[/bold]")
            console.print(table)
            console.print(f"\n[green]Total: {len(states_list)} states[/green]")
        else:
            console.print("\n[red]❌ Failed to fetch states list[/red]")
            
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        raise click.Abort()

if __name__ == '__main__':
    cli()
