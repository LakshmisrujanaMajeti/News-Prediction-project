import requests
import json

def test_system():
    """Test the fake news detection system"""
    test_cases = [
        "AP 10th results released",
        "Earthquake hits Japan, tsunami warning issued",
        "Aliens land in New York City",
        "COVID-19 vaccine proven 100% effective",
        "India wins cricket world cup"
    ]
    
    url = 'http://localhost:8000/verify'
    
    for test_text in test_cases:
        print(f"\n{'='*60}")
        print(f"Testing: {test_text}")
        print('='*60)
        
        try:
            response = requests.post(url, data={'text': test_text}, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                
                print(f"✅ Verdict: {result['verdict']}")
                print(f"📊 Confidence: {result['confidence']*100:.1f}%")
                print(f"🎯 Weighted Score: {result['weighted_score']*100:.1f}%")
                print(f"💡 Explanation: {result['explanation']}")
                
                print("\n📈 Component Scores:")
                for key, value in result['component_scores'].items():
                    print(f"  • {key.replace('_', ' ').title()}: {value*100:.1f}%")
                    
                print(f"\n📰 Articles Found: {result['articles_found']}")
                print(f"🛡️ Trusted Articles: {result['trusted_articles_found']}")
                
                if result['supporting_articles']:
                    print("\n🔍 Top Trusted Sources:")
                    for i, article in enumerate(result['supporting_articles'][:3], 1):
                        print(f"  {i}. {article['source']}: {article['title'][:50]}...")
                        
            else:
                print(f"❌ Error {response.status_code}: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Backend not running. Start it with: python backend/main.py")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🚀 Fake News Detection System Test")
    print("🔗 API: http://localhost:8000")
    print("="*60)
    test_system()