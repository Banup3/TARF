"""
eCourts Web API Interface

A simple Flask-based REST API for the eCourts Fetcher.
This provides HTTP endpoints to access eCourts functionality.

Run with: python web_api.py
Access at: http://localhost:5000
"""

from flask import Flask, jsonify, request, render_template_string, send_file
from flask_cors import CORS
from ecourts_fetcher import ECourtsFetcher
from datetime import datetime
import logging
import os
import tempfile

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# HTML template for the home page
HOME_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>eCourts API</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            border-bottom: 3px solid #667eea;
            padding-bottom: 10px;
        }
        h2 {
            color: #667eea;
            margin-top: 30px;
        }
        .endpoint {
            background: #f8f9fa;
            padding: 15px;
            margin: 10px 0;
            border-left: 4px solid #667eea;
            border-radius: 4px;
        }
        .method {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-weight: bold;
            margin-right: 10px;
        }
        .get { background: #28a745; color: white; }
        .post { background: #007bff; color: white; }
        code {
            background: #e9ecef;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
        }
        pre {
            background: #2d2d2d;
            color: #f8f8f2;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }
        .example {
            margin: 10px 0;
        }
        .badge {
            display: inline-block;
            padding: 3px 8px;
            background: #ffc107;
            color: #000;
            border-radius: 3px;
            font-size: 12px;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>⚖️ eCourts REST API</h1>
        <p>Welcome to the eCourts Case Listing Fetcher API. Use these endpoints to access court case information programmatically.</p>
        
        <h2>📋 Available Endpoints</h2>
        
        <div class="endpoint">
            <span class="method get">GET</span>
            <code>/api/search/&lt;cnr&gt;</code>
            <p><strong>Description:</strong> Search for case details using CNR number</p>
            <div class="example">
                <strong>Example:</strong><br>
                <code>GET /api/search/MHAU019999992015</code>
            </div>
        </div>
        
        <div class="endpoint">
            <span class="method get">GET</span>
            <code>/api/check/&lt;cnr&gt;</code>
            <p><strong>Description:</strong> Check if a case is listed today or tomorrow</p>
            <div class="example">
                <strong>Example:</strong><br>
                <code>GET /api/check/MHAU019999992015</code>
            </div>
        </div>
        
        <div class="endpoint">
            <span class="method post">POST</span>
            <code>/api/causelist</code>
            <span class="badge">CAPTCHA Required</span>
            <p><strong>Description:</strong> Download cause list for a specific date and court</p>
            <div class="example">
                <strong>Request Body:</strong>
                <pre>{
  "state_code": "MH",
  "district_code": "MUM",
  "court_code": "C01",
  "date": "15/10/2025",
  "court_type": "civil",
  "captcha": "ABC123"
}</pre>
            </div>
        </div>
        
        <div class="endpoint">
            <span class="method post">POST</span>
            <code>/api/causelist/pdf</code>
            <span class="badge">CAPTCHA Required</span>
            <p><strong>Description:</strong> Download cause list as PDF file (same params as /api/causelist)</p>
            <div class="example">
                <strong>Returns:</strong> PDF file download<br>
                <strong>Filename:</strong> causelist_[STATE]_[DISTRICT]_[DATE].pdf
            </div>
        </div>
        
        <div class="endpoint">
            <span class="method get">GET</span>
            <code>/api/states</code>
            <p><strong>Description:</strong> Get list of all available states</p>
            <div class="example">
                <strong>Example:</strong><br>
                <code>GET /api/states</code>
            </div>
        </div>
        
        <div class="endpoint">
            <span class="method get">GET</span>
            <code>/api/health</code>
            <p><strong>Description:</strong> Check API health status</p>
        </div>
        
        <h2>📖 Response Format</h2>
        <p>All responses are in JSON format with the following structure:</p>
        <pre>{
  "success": true/false,
  "data": { ... },
  "error": "error message (if any)",
  "timestamp": "ISO 8601 timestamp"
}</pre>
        
        <h2>🔗 Example Usage</h2>
        <p>Using curl:</p>
        <pre>curl http://localhost:5000/api/search/MHAU019999992015</pre>
        
        <p>Using Python requests:</p>
        <pre>import requests
response = requests.get('http://localhost:5000/api/search/MHAU019999992015')
data = response.json()</pre>
        
        <h2>⚠️ Important Notes</h2>
        <ul>
            <li>This API is for educational purposes only</li>
            <li>Rate limiting is recommended for production use</li>
            <li>CAPTCHA is required for cause list downloads</li>
            <li>Always verify critical information through official channels</li>
        </ul>
        
        <p style="margin-top: 40px; color: #666; text-align: center;">
            <small>eCourts Fetcher API v0.1.0 | 
            <a href="https://services.ecourts.gov.in/ecourtindia_v6/" target="_blank">eCourts Website</a></small>
        </p>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    """Home page with API documentation"""
    return render_template_string(HOME_TEMPLATE)

@app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'success': True,
        'status': 'healthy',
        'version': '0.1.0',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/search/<cnr>')
def search_by_cnr(cnr):
    """Search for case details using CNR"""
    try:
        logger.info(f"Searching for CNR: {cnr}")
        
        fetcher = ECourtsFetcher()
        result = fetcher.search_by_cnr(cnr)
        
        if result:
            return jsonify({
                'success': True,
                'data': result,
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Case not found or invalid CNR',
                'timestamp': datetime.now().isoformat()
            }), 404
            
    except Exception as e:
        logger.error(f"Error in search_by_cnr: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/check/<cnr>')
def check_listing(cnr):
    """Check if a case is listed today or tomorrow"""
    try:
        logger.info(f"Checking listing for CNR: {cnr}")
        
        fetcher = ECourtsFetcher()
        result = fetcher.check_case_listing(cnr=cnr)
        
        if result:
            return jsonify({
                'success': True,
                'data': result,
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to check listing',
                'timestamp': datetime.now().isoformat()
            }), 404
            
    except Exception as e:
        logger.error(f"Error in check_listing: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/causelist', methods=['POST'])
def get_causelist():
    """Download cause list for a specific date and court"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['state_code', 'district_code', 'court_code']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({
                'success': False,
                'error': f'Missing required fields: {", ".join(missing_fields)}',
                'timestamp': datetime.now().isoformat()
            }), 400
        
        # Parse date if provided
        date_obj = None
        if 'date' in data:
            try:
                date_obj = datetime.strptime(data['date'], '%d/%m/%Y')
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': 'Invalid date format. Use DD/MM/YYYY',
                    'timestamp': datetime.now().isoformat()
                }), 400
        
        logger.info(f"Fetching cause list for {data.get('state_code')}/{data.get('district_code')}")
        
        fetcher = ECourtsFetcher(
            state_code=data['state_code'],
            district_code=data['district_code']
        )
        
        result = fetcher.get_cause_list(
            state_code=data['state_code'],
            district_code=data['district_code'],
            court_code=data['court_code'],
            date=date_obj,
            court_type=data.get('court_type', 'civil'),
            captcha=data.get('captcha')
        )
        
        if result:
            return jsonify({
                'success': True,
                'data': result,
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to fetch cause list',
                'timestamp': datetime.now().isoformat()
            }), 404
            
    except Exception as e:
        logger.error(f"Error in get_causelist: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/causelist/pdf', methods=['POST'])
def get_causelist_pdf():
    """Download cause list as PDF file"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['state_code', 'district_code', 'court_code']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({
                'success': False,
                'error': f'Missing required fields: {", ".join(missing_fields)}',
                'timestamp': datetime.now().isoformat()
            }), 400
        
        # Parse date if provided
        date_obj = None
        if 'date' in data:
            try:
                date_obj = datetime.strptime(data['date'], '%d/%m/%Y')
            except ValueError:
                return jsonify({
                    'success': False,
                    'error': 'Invalid date format. Use DD/MM/YYYY',
                    'timestamp': datetime.now().isoformat()
                }), 400
        else:
            date_obj = datetime.now()
        
        logger.info(f"Generating PDF for cause list: {data.get('state_code')}/{data.get('district_code')}")
        
        fetcher = ECourtsFetcher(
            state_code=data['state_code'],
            district_code=data['district_code']
        )
        
        # Fetch cause list
        result = fetcher.get_cause_list(
            state_code=data['state_code'],
            district_code=data['district_code'],
            court_code=data['court_code'],
            date=date_obj,
            court_type=data.get('court_type', 'civil'),
            captcha=data.get('captcha')
        )
        
        if not result or not result.get('cases'):
            return jsonify({
                'success': False,
                'error': 'Failed to fetch cause list or no cases found',
                'timestamp': datetime.now().isoformat()
            }), 404
        
        # Add state and district codes for PDF
        result['state_code'] = data['state_code']
        result['district_code'] = data['district_code']
        
        # Create temporary PDF file
        temp_dir = tempfile.gettempdir()
        pdf_filename = f"causelist_{data['state_code']}_{data['district_code']}_{date_obj.strftime('%Y%m%d')}.pdf"
        pdf_path = os.path.join(temp_dir, pdf_filename)
        
        # Generate PDF
        success = fetcher.save_cause_list_as_pdf(result, pdf_path)
        
        if success and os.path.exists(pdf_path):
            return send_file(
                pdf_path,
                mimetype='application/pdf',
                as_attachment=True,
                download_name=pdf_filename
            )
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to generate PDF',
                'timestamp': datetime.now().isoformat()
            }), 500
            
    except Exception as e:
        logger.error(f"Error in get_causelist_pdf: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/states')
def get_states():
    """Get list of available states"""
    try:
        logger.info("Fetching states list")
        
        fetcher = ECourtsFetcher()
        states = fetcher.get_states()
        
        if states:
            return jsonify({
                'success': True,
                'data': states,
                'count': len(states),
                'timestamp': datetime.now().isoformat()
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to fetch states',
                'timestamp': datetime.now().isoformat()
            }), 404
            
    except Exception as e:
        logger.error(f"Error in get_states: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found',
        'timestamp': datetime.now().isoformat()
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'success': False,
        'error': 'Internal server error',
        'timestamp': datetime.now().isoformat()
    }), 500

if __name__ == '__main__':
    print("=" * 60)
    print("eCourts Web API Server")
    print("=" * 60)
    print("\nStarting server at http://localhost:5000")
    print("Press Ctrl+C to stop\n")
    print("Available endpoints:")
    print("  - GET  /                     - API Documentation")
    print("  - GET  /api/health           - Health Check")
    print("  - GET  /api/search/<cnr>     - Search by CNR")
    print("  - GET  /api/check/<cnr>      - Check Listing")
    print("  - POST /api/causelist        - Get Cause List (JSON)")
    print("  - POST /api/causelist/pdf    - Get Cause List (PDF)")
    print("  - GET  /api/states           - List States")
    print("=" * 60)
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
