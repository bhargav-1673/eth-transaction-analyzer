from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os
from datetime import datetime

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.database_manager import DatabaseManager
from src.blockchain_connector import BlockchainConnector
from src.transaction_analyzer import TransactionAnalyzer
from src.threat_scorer import ThreatScorer
from src.multi_chain_manager import MultiChainManager

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize components
db = DatabaseManager()
blockchain = BlockchainConnector()
analyzer = TransactionAnalyzer()
scorer = ThreatScorer()
chain_manager = MultiChainManager()

@app.route('/')
def home():
    """API home endpoint"""
    return jsonify({
        'message': 'Ethereum Transaction Analyzer API',
        'version': '1.0.0',
        'endpoints': {
            '/api/health': 'Health check',
            '/api/stats': 'Get dashboard statistics',
            '/api/transactions': 'Get analyzed transactions',
            '/api/alerts': 'Get security alerts',
            '/api/analyze': 'Analyze a transaction',
            '/api/chains': 'Get blockchain status'
        }
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'blockchain_connected': blockchain.connected,
        'database_connected': True  # Simple check
    })

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get dashboard statistics"""
    stats = db.get_dashboard_stats()
    return jsonify(stats)

@app.route('/api/transactions', methods=['GET'])
def get_transactions():
    """Get analyzed transactions with pagination"""
    limit = request.args.get('limit', 50, type=int)
    offset = request.args.get('offset', 0, type=int)
    risk_level = request.args.get('risk_level', '')
    
    transactions = db.get_recent_transactions(limit=1000)  # Get more for filtering
    
    # Apply filters
    if risk_level:
        transactions = [tx for tx in transactions if tx[8] == risk_level.upper()]
    
    # Apply pagination
    paginated_transactions = transactions[offset:offset + limit]
    
    # Format response
    formatted_transactions = []
    for tx in paginated_transactions:
        formatted_transactions.append({
            'id': tx[0],
            'tx_hash': tx[1],
            'block_number': tx[2],
            'from_address': tx[3],
            'to_address': tx[4],
            'value_eth': tx[5],
            'gas_price_gwei': tx[6],
            'risk_score': tx[7],
            'risk_level': tx[8],
            'risk_factors': tx[9],
            'timestamp': tx[10]
        })
    
    return jsonify({
        'transactions': formatted_transactions,
        'pagination': {
            'total': len(transactions),
            'limit': limit,
            'offset': offset,
            'has_more': (offset + limit) < len(transactions)
        }
    })

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    """Get security alerts"""
    unacknowledged_only = request.args.get('unacknowledged', 'true').lower() == 'true'
    limit = request.args.get('limit', 20, type=int)
    
    alerts = db.get_alerts(unacknowledged_only=unacknowledged_only, limit=limit)
    
    formatted_alerts = []
    for alert in alerts:
        formatted_alerts.append({
            'id': alert[0],
            'tx_hash': alert[1],
            'block_number': alert[2],
            'alert_type': alert[3],
            'risk_score': alert[4],
            'description': alert[5],
            'timestamp': alert[6],
            'acknowledged': bool(alert[7])
        })
    
    return jsonify({'alerts': formatted_alerts})

@app.route('/api/alerts/<int:alert_id>/acknowledge', methods=['POST'])
def acknowledge_alert(alert_id):
    """Acknowledge an alert"""
    success = db.acknowledge_alert(alert_id)
    return jsonify({
        'success': success,
        'message': 'Alert acknowledged' if success else 'Failed to acknowledge alert'
    })

@app.route('/api/analyze/transaction', methods=['POST'])
def analyze_transaction():
    """Analyze a specific transaction"""
    data = request.json
    
    if not data or 'tx_hash' not in data:
        return jsonify({'error': 'Transaction hash required'}), 400
    
    tx_hash = data['tx_hash']
    chain = data.get('chain', 'ethereum')
    
    try:
        # Get transaction from blockchain
        w3 = chain_manager.get_chain(chain)
        if not w3:
            return jsonify({'error': f'Chain {chain} not available'}), 400
        
        tx_receipt = w3.eth.get_transaction_receipt(tx_hash)
        if not tx_receipt:
            return jsonify({'error': 'Transaction not found'}), 404
        
        tx = w3.eth.get_transaction(tx_hash)
        
        # Convert to analysis format
        tx_value_eth = tx.value / 1e18 if hasattr(tx, 'value') else 0
        tx_gas_gwei = tx.gasPrice / 1e9 if hasattr(tx, 'gasPrice') else 0
        
        tx_data = {
            'tx_hash': tx_hash,
            'block_number': tx_receipt.blockNumber,
            'from_address': tx['from'],
            'to_address': tx['to'],
            'value_eth': round(tx_value_eth, 6),
            'gas_price_gwei': round(tx_gas_gwei, 2),
            'input_data': tx.get('input', '0x')
        }
        
        # Analyze transaction
        risk_factors = analyzer.analyze_transaction(tx_data)
        risk_analysis = scorer.analyze_transaction_risk(risk_factors)
        
        # Save to database
        db.save_transaction_analysis({
            **tx_data,
            'risk_score': risk_analysis['risk_score'],
            'risk_level': risk_analysis['risk_level'],
            'risk_factors': risk_factors
        })
        
        return jsonify({
            'transaction': tx_data,
            'risk_analysis': risk_analysis,
            'risk_factors': risk_factors
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze/block', methods=['POST'])
def analyze_block():
    """Analyze all transactions in a block"""
    data = request.json
    
    if not data or 'block_number' not in data:
        return jsonify({'error': 'Block number required'}), 400
    
    block_number = data['block_number']
    chain = data.get('chain', 'ethereum')
    
    try:
        w3 = chain_manager.get_chain(chain)
        if not w3:
            return jsonify({'error': f'Chain {chain} not available'}), 400
        
        transactions = w3.eth.get_block(block_number, full_transactions=True).transactions
        
        results = {
            'block_number': block_number,
            'chain': chain,
            'transactions_analyzed': len(transactions),
            'analysis_results': []
        }
        
        for tx in transactions[:50]:  # Limit to 50 transactions
            tx_value_eth = tx.value / 1e18 if hasattr(tx, 'value') else 0
            tx_gas_gwei = tx.gasPrice / 1e9 if hasattr(tx, 'gasPrice') else 0
            
            tx_data = {
                'tx_hash': tx.hash.hex(),
                'from_address': tx['from'],
                'to_address': tx['to'],
                'value_eth': round(tx_value_eth, 6),
                'gas_price_gwei': round(tx_gas_gwei, 2)
            }
            
            risk_factors = analyzer.analyze_transaction(tx_data)
            risk_analysis = scorer.analyze_transaction_risk(risk_factors)
            
            results['analysis_results'].append({
                'transaction': tx_data,
                'risk_analysis': risk_analysis
            })
        
        return jsonify(results)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chains', methods=['GET'])
def get_chains():
    """Get status of all supported blockchains"""
    status = chain_manager.get_all_chain_status()
    return jsonify(status)

@app.route('/api/export/transactions', methods=['GET'])
def export_transactions():
    """Export transactions to CSV"""
    filename = db.export_to_csv('analyzed_transactions')
    if filename:
        return jsonify({
            'success': True,
            'message': f'Exported to {filename}',
            'filename': filename
        })
    else:
        return jsonify({'success': False, 'error': 'Export failed'}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

def run_api_server(host='127.0.0.1', port=5000, debug=False):
    """Run the API server"""
    print(" Starting Ethereum Transaction Analyzer API Server...")
    print(f"    URL: http://{host}:{port}")
    print(f"    Debug mode: {debug}")
    print("   Endpoints:")
    print("     GET  /api/health          - Health check")
    print("     GET  /api/stats           - Dashboard statistics")
    print("     GET  /api/transactions    - Analyzed transactions")
    print("     GET  /api/alerts          - Security alerts")
    print("     POST /api/analyze/transaction - Analyze transaction")
    print("     GET  /api/chains          - Blockchain status")
    
    app.run(host=host, port=port, debug=debug)

if __name__ == '__main__':
    run_api_server(debug=True)
