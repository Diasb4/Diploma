import argparse
import os
from getpass import getpass
from uuid import uuid4

from .db import connect, initialize
from .security import password_hash
from .demo import seed_demo
from .topic_model import fetch_bge


def main():
    parser = argparse.ArgumentParser(description="Manage the MAS database and test accounts")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init-db")
    demo = commands.add_parser("seed-demo", help="Create synthetic demo data in an empty database")
    demo.add_argument("--reuse", action="store_true", help="Keep a previously seeded demo database with matching credentials")
    commands.add_parser("fetch-model", help="Download the pinned BGE-M3 model into the local cache")
    account = commands.add_parser("create-account")
    account.add_argument("username")
    account.add_argument("role", choices=["student", "supervisor", "coordinator"])
    account.add_argument("name")
    args = parser.parse_args()

    if args.command == "init-db":
        initialize()
        return

    if args.command == "fetch-model":
        print(fetch_bge())
        return

    if args.command == "seed-demo":
        demo_password = os.environ.get("MAS_DEMO_PASSWORD") or getpass("Demo account password: ")
        try:
            cycle = seed_demo(demo_password, reuse=args.reuse)
        except ValueError as error:
            parser.error(str(error))
        print(f"Synthetic demonstration cycle: {cycle}")
        print("Accounts: demo-coordinator, demo-student-1 through demo-student-6, demo-supervisor-1 through demo-supervisor-4")
        return

    password = getpass("Password: ")
    if len(password) < 12 or password != getpass("Confirm password: "):
        parser.error("Passwords must match and have at least 12 characters")
    account_id = uuid4().hex
    with connect() as connection:
        connection.execute(
            """INSERT INTO mas_accounts (id, username, role, name, password_hash)
               VALUES (%s, %s, %s, %s, %s)""",
            (account_id, args.username, args.role, args.name, password_hash(password)),
        )
    print(account_id)


if __name__ == "__main__":
    main()
