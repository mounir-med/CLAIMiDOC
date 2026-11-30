"""Test de l'endpoint /auth/login via HTTP. Usage : python scripts/test_api_login.py"""
import requests

BASE_URL = "http://localhost:8000"

# Test avec les bonnes credentials
username = "gaspard.gestionnaire"
password = "MotDePasseDemo2026"

print(f"Test de connexion à {BASE_URL}/auth/login")
print(f"Username: {username}")
print(f"Password: {password}")
print()

try:
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"username": username, "password": password},
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    print()
    
    if response.status_code == 200:
        data = response.json()
        print("✓ Connexion réussie!")
        print(f"  Token: {data.get('access_token', 'N/A')[:50]}...")
        print(f"  Role: {data.get('role', 'N/A')}")
        print(f"  Username: {data.get('username', 'N/A')}")
    else:
        print("❌ Connexion échouée")
        
except Exception as e:
    print(f"❌ Erreur: {e}")
