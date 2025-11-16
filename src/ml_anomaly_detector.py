import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import pickle
import os
import sys
from datetime import datetime

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

class MLAnomalyDetector:
    def __init__(self, model_path='models/anomaly_detector.pkl'):
        """Initialize ML-based anomaly detector"""
        self.model_path = model_path
        self.scaler = StandardScaler()
        self.model = None
        self.is_trained = False
        self._ensure_model_directory()
        self._load_model()
        print(" ML anomaly detector initialized")

    def _ensure_model_directory(self):
        """Create models directory if it doesn't exist"""
        model_dir = os.path.dirname(self.model_path)
        if model_dir and not os.path.exists(model_dir):
            os.makedirs(model_dir)
            print(f" Created model directory: {model_dir}")

    def _load_model(self):
        """Load trained model if exists"""
        try:
            if os.path.exists(self.model_path):
                with open(self.model_path, 'rb') as f:
                    saved_data = pickle.load(f)
                    self.model = saved_data['model']
                    self.scaler = saved_data['scaler']
                    self.is_trained = True
                print(" Pre-trained model loaded")
        except Exception as e:
            print(f"  Could not load model: {e}")

    def extract_features(self, transaction_data):
        """
        Extract features from transaction data for ML model
        
        Args:
            transaction_data: Dictionary with transaction details
            
        Returns:
            numpy.array: Feature vector
        """
        try:
            features = []
            
            # 1. Value-based features
            value_eth = transaction_data.get('value_eth', 0)
            features.extend([
                value_eth,  # Raw value
                np.log1p(value_eth),  # Log value for normalization
                1 if value_eth == 0 else 0,  # Is zero value
            ])
            
            # 2. Gas price features
            gas_price = transaction_data.get('gas_price_gwei', 0)
            features.extend([
                gas_price,  # Raw gas price
                np.log1p(gas_price),  # Log gas price
                1 if gas_price > 100 else 0,  # High gas flag
            ])
            
            # 3. Address pattern features
            to_address = str(transaction_data.get('to_address', ''))
            from_address = str(transaction_data.get('from_address', ''))
            
            # Check for burn addresses
            burn_addresses = [
                '0x0000000000000000000000000000000000000000',
                '0x000000000000000000000000000000000000dead'
            ]
            features.extend([
                1 if to_address.lower() in [addr.lower() for addr in burn_addresses] else 0,
                1 if from_address.lower() in [addr.lower() for addr in burn_addresses] else 0,
            ])
            
            # 4. Transaction type features
            features.extend([
                1 if to_address == 'Contract Creation' else 0,  # Contract creation
                1 if transaction_data.get('input_data') not in ['0x', ''] else 0,  # Has data
            ])
            
            # 5. Risk factor counts (from rule-based system)
            risk_factors = transaction_data.get('risk_factors', [])
            features.extend([
                len(risk_factors),  # Number of risk factors
                sum(score for _, score in risk_factors),  # Total risk score
            ])
            
            return np.array(features).reshape(1, -1)
            
        except Exception as e:
            print(f" Feature extraction failed: {e}")
            return np.zeros((1, 12))  # Return zero features on error

    def train_model(self, transactions_data):
        """
        Train the anomaly detection model
        
        Args:
            transactions_data: List of transaction dictionaries for training
        """
        try:
            print(" Training ML anomaly detection model...")
            
            if len(transactions_data) < 50:
                print("  Need at least 50 transactions for training")
                return False
            
            # Extract features
            features_list = []
            for tx in transactions_data:
                features = self.extract_features(tx)
                features_list.append(features.flatten())
            
            X = np.array(features_list)
            
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Train Isolation Forest model
            self.model = IsolationForest(
                n_estimators=100,
                contamination=0.1,  # Expect 10% anomalies
                random_state=42
            )
            self.model.fit(X_scaled)
            
            # Save model
            self._save_model()
            self.is_trained = True
            
            print(f" Model trained on {len(transactions_data)} transactions")
            return True
            
        except Exception as e:
            print(f" Model training failed: {e}")
            return False

    def _save_model(self):
        """Save trained model to disk"""
        try:
            with open(self.model_path, 'wb') as f:
                pickle.dump({
                    'model': self.model,
                    'scaler': self.scaler,
                    'trained_at': datetime.now()
                }, f)
            print(" Model saved to disk")
        except Exception as e:
            print(f" Model save failed: {e}")

    def predict_anomaly(self, transaction_data):
        """
        Predict if a transaction is anomalous
        
        Args:
            transaction_data: Transaction dictionary
            
        Returns:
            dict: Prediction results with score and anomaly flag
        """
        if not self.is_trained:
            return {
                'anomaly_score': 0,
                'is_anomaly': False,
                'confidence': 0,
                'message': 'Model not trained'
            }
        
        try:
            # Extract features
            features = self.extract_features(transaction_data)
            
            # Scale features
            features_scaled = self.scaler.transform(features)
            
            # Predict anomaly
            anomaly_score = self.model.decision_function(features_scaled)[0]
            is_anomaly = self.model.predict(features_scaled)[0] == -1
            
            # Convert to confidence score (0-100)
            confidence = max(0, min(100, (anomaly_score + 0.5) * 100))
            
            return {
                'anomaly_score': float(anomaly_score),
                'is_anomaly': bool(is_anomaly),
                'confidence': float(confidence),
                'message': 'ANOMALY DETECTED' if is_anomaly else 'Normal transaction'
            }
            
        except Exception as e:
            print(f" Anomaly prediction failed: {e}")
            return {
                'anomaly_score': 0,
                'is_anomaly': False,
                'confidence': 0,
                'message': f'Prediction error: {e}'
            }

    def enhance_risk_analysis(self, transaction_data, rule_based_risk_factors):
        """
        Enhance rule-based risk analysis with ML predictions
        
        Args:
            transaction_data: Transaction dictionary
            rule_based_risk_factors: Risk factors from rule-based system
            
        Returns:
            dict: Enhanced risk analysis
        """
        ml_prediction = self.predict_anomaly(transaction_data)
        
        enhanced_factors = rule_based_risk_factors.copy()
        
        # Add ML-based risk factor if anomaly detected
        if ml_prediction['is_anomaly']:
            ml_risk_score = min(25, int(ml_prediction['confidence'] / 4))
            if ml_risk_score > 0:
                enhanced_factors.append(
                    (f"ML Anomaly Detection (confidence: {ml_prediction['confidence']:.1f}%)", ml_risk_score)
                )
        
        return {
            'rule_based_factors': rule_based_risk_factors,
            'ml_prediction': ml_prediction,
            'enhanced_factors': enhanced_factors,
            'final_risk_score': sum(score for _, score in enhanced_factors)
        }

# Test function with sample data
def test_ml_detector():
    """Test the ML anomaly detector"""
    print(" Testing ML anomaly detector...")
    
    detector = MLAnomalyDetector()
    
    # Create sample transactions for testing
    sample_transactions = []
    for i in range(100):
        sample_tx = {
            'tx_hash': f'0x{"a" * 40}{i:02d}',
            'block_number': 23799000 + i,
            'from_address': f'0x{"b" * 40}',
            'to_address': f'0x{"c" * 40}' if i < 95 else '0x0000000000000000000000000000000000000000',
            'value_eth': max(0.001, np.random.exponential(0.1)),
            'gas_price_gwei': max(10, np.random.normal(50, 20)),
            'input_data': '0x' if i < 80 else '0xa9059cbb0000000000000000000000000000000000000000000000000000000000000000',
            'risk_factors': [] if i < 90 else [('Test risk', 20)]
        }
        sample_transactions.append(sample_tx)
    
    # Train model
    success = detector.train_model(sample_transactions)
    
    if success:
        # Test prediction
        test_tx = {
            'tx_hash': '0xtest1234567890abcdef',
            'block_number': 23799128,
            'from_address': '0x742d35Cc6634C0532925a3b8Dc2384e4608656d8',
            'to_address': '0x0000000000000000000000000000000000000000',
            'value_eth': 0.0,
            'gas_price_gwei': 150.5,
            'risk_factors': [('Burn address interaction', 30)]
        }
        
        prediction = detector.predict_anomaly(test_tx)
        print(f"ML Prediction: {prediction}")
        
        enhanced_analysis = detector.enhance_risk_analysis(test_tx, [('Test factor', 20)])
        print(f"Enhanced Analysis: {enhanced_analysis}")

if __name__ == "__main__":
    test_ml_detector()
