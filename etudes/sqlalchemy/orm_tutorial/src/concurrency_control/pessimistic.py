import time
from concurrent.futures import ThreadPoolExecutor
from threading import Lock

from sqlalchemy import select

from concurrency_control.db import get_session
from concurrency_control.models import User

u = User(name="spongebob")

with get_session() as session, session.begin():
    session.add(u)
    session.flush()  # Flush to get user id
    id = u.id
# INSERT INTO user (version_id, name) VALUES (?, ?) RETURNING id

with get_session() as session:
    u = session.execute(select(User).where(User.name == "spongebob")).scalar_one()
# SELECT user.id, user.version_id, user.name FROM user WHERE user.name = ?

print(f"User {u.name} has id {id} and version_id {u.version_id}")

update_lock = Lock()


def get_user(uid: int):
    with get_session() as session:
        u = session.execute(select(User).where(User.id == uid)).scalar_one()
    return u


def update_user_name(
    uid: int, new_name: str, sleep_before: float = 0, sleep_after: float = 0
):
    # we are using Pytohon lock as SQLite does not support FOR UPDATE locking, but this is just for demonstration purposes
    with update_lock:
        with get_session() as session, session.begin():
            time.sleep(sleep_before)
            print(
                f"Updating user {uid} to name {new_name} with sleep_before {sleep_before}"
            )
            u = session.execute(
                select(User).where(User.id == uid).with_for_update()
            ).scalar_one()
            print(
                f"Locked user {u.id} with name {u.name} and version_id {u.version_id}"
            )
            time.sleep(sleep_after)
            u.name = new_name
    u = get_user(uid)
    print(f"Updated user {u.id} to name {u.name} with version_id {u.version_id}")


with ThreadPoolExecutor(max_workers=2) as executor:
    updates = (
        executor.submit(
            update_user_name, id, "squarepants", sleep_before=0, sleep_after=10
        ),
        executor.submit(update_user_name, id, "patrick", sleep_before=2, sleep_after=0),
    )
    for update in updates:
        update.result()


# The above code demonstrates pessimistic locking in SQLAlchemy. It simulates concurrent
# updates to a user record in a database. The `update_user_name` function locks the user
# record for update using `with_for_update()`, ensuring that only one thread can modify
# the record at a time. The `sleep_before` and `sleep_after` parameters simulate delays to
# illustrate how the locking mechanism works.
# -> session 1 -> select and lock user -> start sleeping to allow session 2 to attempt to lock the same user
# -> session 2 -> sleep to allow session 1 to acquire lock -> attempt to get a lock -> wait for session 1 to release lock
# -> session 1 -> update user name to "squarepants" and commit -> release the lock
# -> session 2 -> select and lock user -> update user name to "patrick" and commit
