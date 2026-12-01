import time
from concurrent.futures import ThreadPoolExecutor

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


# Below we simulate concurrency control with retry logic from two different sessions using concurrent threads.

print("\n#### Simulating concurrent updates with retry logic...\n")


def get_user(uid: int):
    with get_session() as session:
        u = session.execute(select(User).where(User.id == uid)).scalar_one()
    return u


def update_user_name(
    uid: int, new_name: str, sleep_before: float = 0, sleep_after: float = 0
):
    attempts = 0
    while attempts < 3:
        try:
            with get_session() as session, session.begin():
                time.sleep(sleep_before)
                print(
                    f">> Updating user {uid} to name {new_name} with sleep_before {sleep_before}"
                )
                u = session.execute(select(User).where(User.id == uid)).scalar_one()
                time.sleep(sleep_after)
                u.name = new_name
            u = get_user(uid)
            print(
                f">> Updated user {u.id} to name {u.name} with version_id {u.version_id}"
            )
            return
        except StaleDataError as e:
            attempts += 1
            print(f">> StaleDataError: {e}. Retrying... (attempt {attempts})")
    print(f">> Failed to update user {uid} to name {new_name} after 3 attempts.")


id = u.id
with ThreadPoolExecutor(max_workers=2) as executor:
    updates = (
        executor.submit(
            update_user_name, id, "squarepants", sleep_before=0, sleep_after=10
        ),
        executor.submit(update_user_name, id, "patrick", sleep_before=2, sleep_after=0),
    )
    for update in updates:
        update.result()


# #### Simulating concurrent updates with retry logic...
# >> Updating user 1 to name squarepants with sleep_before 0
# >> Updating user 1 to name patrick with sleep_before 2
# >> Updated user 1 to name patrick with version_id 4
# >> StaleDataError: UPDATE statement on table 'user' expected to update 1 row(s); 0 were matched.. Retrying... (attempt 1)
# >> Updating user 1 to name squarepants with sleep_before 0
# >> Updated user 1 to name squarepants with version_id 5
