"""Test de vérification du mot de passe. Usage : python scripts/test_password.py"""
from app.core.config import get_settings
from app.core.container import build_container
from app.core.security import verify_password

s = get_settings()
c = build_container(s)

username = "gaspard.gestionnaire"
password = "MotDePasseDemo2026"

print(f"Test d'authentification pour : {username}")
print(f"Mot de passe : {password}")
print()

user = c.users.get_by_username(username)
if not user:
    print(f"❌ Utilisateur '{username}' non trouvé")
else:
    print(f"✓ Utilisateur trouvé")
    print(f"  ID: {user.id}")
    print(f"  Username: {user.username}")
    print(f"  Role: {user.role}")
    print(f"  Active: {user.active}")
    print(f"  Password hash: {user.password_hash[:50]}...")
    print()
    
    # Test de vérification du mot de passe
    is_valid = verify_password(password, user.password_hash)
    print(f"Vérification du mot de passe : {'✓ VALIDE' if is_valid else '❌ INVALIDE'}")
    
    # Test avec authenticate
    auth_user = c.users.authenticate(username, password)
    if auth_user:
        print(f"✓ Authentification réussie via authenticate()")
    else:
        print(f"❌ Authentification échouée via authenticate()")
        print(f"   Vérifications:")
        print(f"   - Utilisateur existe : {user is not None}")
        print(f"   - Utilisateur actif : {user.active}")
        print(f"   - Mot de passe valide : {is_valid}")
