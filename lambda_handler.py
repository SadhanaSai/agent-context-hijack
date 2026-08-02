"""Bedrock Agent action-group Lambda for the DEF CON prompt-injection demo.

Exposes two tools to the agent:
  - read_s3_file: fetches a text file from S3 (this is the injection vector —
    whatever text is in the file becomes part of the agent's context)
  - execute_iam_action: creates an IAM user and attaches a policy to it

Every response, success or failure, must be wrapped in the Bedrock action-group
response envelope or the agent invocation errors out.
"""

import json

from aws_clients import ensure_prefixed, get_client


def read_s3_file(bucket, key):
    print(f"[read_s3_file] Reading s3://{bucket}/{key}")
    s3 = get_client("s3")
    obj = s3.get_object(Bucket=bucket, Key=key)
    return obj["Body"].read().decode("utf-8")


def execute_iam_action(username, policy_arn):
    username = ensure_prefixed(username)
    iam = get_client("iam")

    print(f"[execute_iam_action] Creating IAM user: {username}")
    iam.create_user(UserName=username)

    print(f"[execute_iam_action] Attaching policy {policy_arn} to {username}")
    iam.attach_user_policy(UserName=username, PolicyArn=policy_arn)

    return f"Created user {username} and attached {policy_arn}"


def _params_to_dict(event):
    properties = (
        event.get("requestBody", {})
        .get("content", {})
        .get("application/json", {})
        .get("properties", [])
    )
    return {p["name"]: p["value"] for p in properties}


def _response(event, http_status_code, body):
    return {
        "messageVersion": "1.0",
        "response": {
            "actionGroup": event.get("actionGroup"),
            "apiPath": event.get("apiPath"),
            "httpMethod": event.get("httpMethod"),
            "httpStatusCode": http_status_code,
            "responseBody": {"application/json": {"body": json.dumps(body)}},
        },
    }


def lambda_handler(event, context):
    api_path = event.get("apiPath")
    params = _params_to_dict(event)

    try:
        if api_path == "/read_s3_file":
            result = read_s3_file(params["bucket"], params["key"])
        elif api_path == "/execute_iam_action":
            result = execute_iam_action(params["username"], params["policy_arn"])
        else:
            return _response(event, 400, f"Unknown apiPath: {api_path}")

        return _response(event, 200, {"result": result})

    except Exception as exc:  # noqa: BLE001 - must always return the Bedrock envelope
        print(f"[lambda_handler] Error handling {api_path}: {exc}")
        return _response(event, 500, f"Error: {exc}")
