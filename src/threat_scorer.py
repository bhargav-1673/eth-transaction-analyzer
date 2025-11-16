class ThreatScorer:
    def __init__(self):
        """Initialize the threat scoring system"""
        self.risk_weights = {
            "Burn address interaction": 30,
            "Suspicious gas price": 25,
            "Zero value with data payload": 20,
            "Contract creation with no value": 15,
            "Known phishing address": 50,
            "Unverified contract": 15
        }
        print(" Threat scorer initialized")
    
    def calculate_risk_score(self, risk_factors):
        """
        Calculate overall risk score from risk factors
        
        Args:
            risk_factors: List of tuples (description, score)
            
        Returns:
            int: Total risk score (0-100)
        """
        if not risk_factors:
            return 0
        
        total_score = sum(score for _, score in risk_factors)
        return min(total_score, 100)  # Cap at 100
    
    def get_risk_level(self, score):
        """
        Convert numerical score to risk level
        
        Args:
            score: Risk score (0-100)
            
        Returns:
            str: Risk level (LOW, MEDIUM, HIGH, CRITICAL)
        """
        if score >= 80:
            return "CRITICAL"
        elif score >= 60:
            return "HIGH"
        elif score >= 40:
            return "MEDIUM"
        elif score >= 20:
            return "LOW"
        else:
            return "SAFE"
    
    def get_risk_color(self, risk_level):
        """
        Get color code for risk level (for console output)
        
        Args:
            risk_level: Risk level string
            
        Returns:
            str: Color code
        """
        colors = {
            "SAFE": "",
            "LOW": "", 
            "MEDIUM": "",
            "HIGH": "",
            "CRITICAL": ""
        }
        return colors.get(risk_level, "")
    
    def analyze_transaction_risk(self, risk_factors):
        """
        Complete risk analysis for a transaction
        
        Args:
            risk_factors: List of risk factors
            
        Returns:
            dict: Complete risk analysis
        """
        score = self.calculate_risk_score(risk_factors)
        risk_level = self.get_risk_level(score)
        risk_color = self.get_risk_color(risk_level)
        
        return {
            'risk_score': score,
            'risk_level': risk_level,
            'risk_color': risk_color,
            'risk_factors': risk_factors,
            'factor_count': len(risk_factors)
        }

# Test function
def test_threat_scorer():
    """Test the threat scoring system"""
    print(" Testing threat scorer...")
    scorer = ThreatScorer()
    
    test_cases = [
        [("Burn address interaction", 30), ("Suspicious gas price", 25)],
        [("Zero value with data payload", 20)],
        [("Contract creation with no value", 15)],
        [],
        [("Burn address interaction", 30), ("Suspicious gas price", 25), ("Zero value with data payload", 20)]
    ]
    
    print("Risk scoring test cases:")
    for i, factors in enumerate(test_cases):
        analysis = scorer.analyze_transaction_risk(factors)
        print(f"  Case {i+1}:")
        print(f"    Score: {analysis['risk_score']}")
        print(f"    Level: {analysis['risk_color']} {analysis['risk_level']}")
        print(f"    Factors: {len(factors)}")

if __name__ == "__main__":
    test_threat_scorer()
