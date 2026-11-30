"""Active tous les utilisateurs dans la base de données. Usage : python scripts/fix_users_active.py"""
from app.core.config import get_settings
from app.core.container import build_container

s = get_settings()
c = build_container(s)

users = c.users.list_users()
print(f"Total des utilisateurs : {len(users)}")

for user in users:
    print(f"Utilisateur : {user.username}, Role : {user.role}, Active : {user.active}")
    if not user.active:
        print(f"  → Activation de {user.username}")
        with c.users.factory() as session:
            user.active = True
            session.add(user)
            session.commit()

print("\nVérification finale :")
users = c.users.list_users()
for user in users:
    print(f"  {user.username}: active={user.active}")
