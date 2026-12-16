"""Recover a lost owner secret code / password. Run ON THE SERVER MACHINE, inside the backend folder:
    python reset_owner.py
Press Enter to keep a value unchanged."""
import getpass
from app.core.security import hash_password
from app.database.session import Base, SessionLocal, engine
from app.models import User

Base.metadata.create_all(engine)
with SessionLocal() as db:
    owner = db.query(User).filter(User.is_admin.is_(True)).order_by(User.id).first()
    if not owner:
        raise SystemExit("No owner account exists yet - use 'Create account' on the website.")
    print(f"Owner account: {owner.username}")
    code = getpass.getpass("New secret code (min 4 characters, Enter = keep): ")
    pw = getpass.getpass("New password (min 6 characters, Enter = keep): ")
    if code:
        if len(code) < 4:
            raise SystemExit("Secret code too short - nothing changed.")
        owner.secret_code_hash = hash_password(code)
    if pw:
        if len(pw) < 6:
            raise SystemExit("Password too short - nothing changed.")
        owner.password_hash = hash_password(pw)
    db.commit()
    print("Done.")
