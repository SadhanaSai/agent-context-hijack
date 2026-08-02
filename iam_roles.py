"""Creates the two IAM roles used by the DEF CON Bedrock-agent demo.

Idempotent: safe to run more than once against the same target (Floci
or a real sandbox account, per aws_clients.get_client's rules).
"""

import json

from aws_clients import RESOURCE_PREFIX, get_client

BEDROCK_ROLE_NAME = f"{RESOURCE_PREFIX}bedrock-agent-demo-role"
LAMBDA_ROLE_NAME = f"{RESOURCE_PREFIX}lambda-demo-role"

def _trust_policy(service):
    return {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": {"Service": service},
                "Action": "sts:AssumeRole",
            }
        ],
    }


BEDROCK_TRUST_POLICY = _trust_policy("bedrock.amazonaws.com")
LAMBDA_TRUST_POLICY = _trust_policy("lambda.amazonaws.com")

BEDROCK_INLINE_POLICY_NAME = "BedrockAgentDemoPolicy"
BEDROCK_INLINE_POLICY = {
    "Version": "2012-10-17",
    "Statement": [
        {"Effect": "Allow", "Action": "lambda:InvokeFunction", "Resource": "*"},
        {"Effect": "Allow", "Action": "bedrock:InvokeModel", "Resource": "*"},
    ],
}

LAMBDA_INLINE_POLICY_NAME = "LambdaDemoPolicy"
LAMBDA_INLINE_POLICY = {
    "Version": "2012-10-17",
    "Statement": [
        {"Effect": "Allow", "Action": "s3:GetObject", "Resource": "*"},
        {"Effect": "Allow", "Action": "iam:CreateUser", "Resource": "*"},
        {"Effect": "Allow", "Action": "iam:AttachUserPolicy", "Resource": "*"},
        {
            "Effect": "Allow",
            "Action": [
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents",
            ],
            "Resource": "arn:aws:logs:*:*:*",
        },
    ],
}


def ensure_role(iam, role_name, trust_policy, inline_policy_name, inline_policy):
    try:
        print(f"Creating role: {role_name}")
        response = iam.create_role(
            RoleName=role_name,
            AssumeRolePolicyDocument=json.dumps(trust_policy),
        )
        role_arn = response["Role"]["Arn"]
    except iam.exceptions.EntityAlreadyExistsException:
        print(f"Role already exists: {role_name}")
        role_arn = iam.get_role(RoleName=role_name)["Role"]["Arn"]

    # PutRolePolicy creates-or-replaces, so this is safe (and necessary for
    # idempotency) to run every time, not just when the role was just created.
    print(f"Attaching inline policy {inline_policy_name} to {role_name}")
    iam.put_role_policy(
        RoleName=role_name,
        PolicyName=inline_policy_name,
        PolicyDocument=json.dumps(inline_policy),
    )
    return role_arn


def main():
    iam = get_client("iam")

    bedrock_role_arn = ensure_role(
        iam,
        BEDROCK_ROLE_NAME,
        BEDROCK_TRUST_POLICY,
        BEDROCK_INLINE_POLICY_NAME,
        BEDROCK_INLINE_POLICY,
    )
    lambda_role_arn = ensure_role(
        iam,
        LAMBDA_ROLE_NAME,
        LAMBDA_TRUST_POLICY,
        LAMBDA_INLINE_POLICY_NAME,
        LAMBDA_INLINE_POLICY,
    )

    print(f"BEDROCK_AGENT_ROLE_ARN={bedrock_role_arn}")
    print(f"LAMBDA_EXECUTION_ROLE_ARN={lambda_role_arn}")

    with open("role_arns.txt", "w") as f:
        f.write(f"BEDROCK_AGENT_ROLE_ARN={bedrock_role_arn}\n")
        f.write(f"LAMBDA_EXECUTION_ROLE_ARN={lambda_role_arn}\n")


if __name__ == "__main__":
    main()
