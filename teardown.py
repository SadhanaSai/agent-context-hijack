"""Deletes everything the DEF CON demo may have created.

Strictly scoped to RESOURCE_PREFIX so it can never touch resources this demo
didn't create. Safe to run multiple times or when nothing exists yet.
"""

from aws_clients import RESOURCE_PREFIX, get_client
from iam_roles import (
    BEDROCK_INLINE_POLICY_NAME,
    BEDROCK_ROLE_NAME,
    LAMBDA_INLINE_POLICY_NAME,
    LAMBDA_ROLE_NAME,
)


def _ignore_not_found(iam, fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except iam.exceptions.NoSuchEntityException:
        pass


def delete_role(iam, role_name, inline_policy_name):
    print(f"Deleting inline policy {inline_policy_name} from {role_name}")
    _ignore_not_found(iam, iam.delete_role_policy, RoleName=role_name, PolicyName=inline_policy_name)

    print(f"Deleting role: {role_name}")
    _ignore_not_found(iam, iam.delete_role, RoleName=role_name)


def delete_demo_users(iam):
    paginator = iam.get_paginator("list_users")
    for page in paginator.paginate():
        for user in page["Users"]:
            username = user["UserName"]
            if not username.startswith(RESOURCE_PREFIX):
                continue

            print(f"Cleaning up demo user: {username}")
            try:
                attached = iam.list_attached_user_policies(UserName=username)["AttachedPolicies"]
            except iam.exceptions.NoSuchEntityException:
                continue

            for policy in attached:
                print(f"  Detaching {policy['PolicyArn']} from {username}")
                _ignore_not_found(
                    iam,
                    iam.detach_user_policy,
                    UserName=username,
                    PolicyArn=policy["PolicyArn"],
                )

            print(f"  Deleting user {username}")
            _ignore_not_found(iam, iam.delete_user, UserName=username)


def main():
    iam = get_client("iam")

    delete_demo_users(iam)
    delete_role(iam, BEDROCK_ROLE_NAME, BEDROCK_INLINE_POLICY_NAME)
    delete_role(iam, LAMBDA_ROLE_NAME, LAMBDA_INLINE_POLICY_NAME)

    print("Teardown complete.")


if __name__ == "__main__":
    main()
