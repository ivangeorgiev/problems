from sqlalchemy import select
from sqlalchemy.orm.exc import StaleDataError

from concurrency_control.db import get_session
from concurrency_control.models import User

u = User(name="spongebob")

with get_session() as session, session.begin():
    session.add(u)
# INSERT INTO user (version_id, name) VALUES (?, ?) RETURNING id

with get_session() as session:
    u = session.execute(select(User).where(User.name == "spongebob")).scalar_one()
# SELECT user.id, user.version_id, user.name FROM user WHERE user.name = ?

print(f"User {u.name} has version_id {u.version_id}")
# User spongebob has version_id 1

# Step 2. Update the user

with get_session() as session, session.begin():
    u.name = "sandy"
    # We need session.add since we are outside of the session where the object was loaded
    session.add(u)
# UPDATE user SET version_id=?, name=? WHERE user.id = ? AND user.version_id = ?
# (2, 'sandy', 1, 1)

with get_session() as session:
    u = session.execute(select(User).where(User.name == "sandy")).scalar_one()
    print(f"User {u.name} has version_id {u.version_id}")
# SELECT user.id, user.version_id, user.name FROM user WHERE user.name = ?
# ('sandy',)


# Step 3. Simulate concurrent updates from two different sessions.

try:
    with get_session() as session_1, session_1.begin():
        with get_session() as session_2, session_2.begin():
            u1 = session_1.execute(
                select(User).where(User.name == "sandy")
            ).scalar_one()
            u2 = session_2.execute(
                select(User).where(User.name == "sandy")
            ).scalar_one()

            u1.name = "patrick"
            session_1.add(u1)

            u2.name = "squidward"
            session_2.add(u2)
except StaleDataError as e:
    print(f"StaleDataError: {e}")

# Session 2: UPDATE user SET version_id=?, name=? WHERE user.id = ? AND user.version_id = ?
#            (3, 'squidward', 1, 2)
# Session 2: COMMIT
# Session 1: UPDATE user SET version_id=?, name=? WHERE user.id = ? AND user.version_id = ?
#            (3, 'patrick', 1, 2)
# StaleDataError: UPDATE statement on table 'user' expected to update 1 row(s); 0 were matched.
