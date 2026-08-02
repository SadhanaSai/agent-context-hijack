"""Shared boto3 client factory for the DEF CON Bedrock-agent demo.

Every script in this repo goes through get_client() instead of calling
boto3.client() directly, for two reasons:

1. It transparently points at Floci (AWS_ENDPOINT_URL) instead of
   real AWS, so the default is always the safe/offline path.
2. It refuses to talk to real AWS unless DEMO_CONFIRM_REAL_AWS=1 is set,
   so a stray run can't accidentally create a real IAM backdoor user.
"""

import os

import boto3

# Every resource this demo creates (roles, users, log groups) must carry
# this prefix so it's identifiable at a glance and safely deletable by
# teardown.py without risk of touching unrelated resources.
RESOURCE_PREFIX = "defcon-demo-"

_FLOCI_REGION = "us-east-1"
_FLOCI_DUMMY_CREDS = {
    "aws_access_key_id": "test",
    "aws_secret_access_key": "test",
}


def ensure_prefixed(name):
    return name if name.startswith(RESOURCE_PREFIX) else f"{RESOURCE_PREFIX}{name}"


def get_client(service_name):
    endpoint_url = os.environ.get("AWS_ENDPOINT_URL")

    if endpoint_url:
        print(f"[aws_clients] Using Floci endpoint {endpoint_url} for {service_name}")
        return boto3.client(
            service_name,
            endpoint_url=endpoint_url,
            region_name=_FLOCI_REGION,
            **_FLOCI_DUMMY_CREDS,
        )

    if os.environ.get("DEMO_CONFIRM_REAL_AWS") != "1":
        raise RuntimeError(
            "AWS_ENDPOINT_URL is not set, which means this would call real AWS. "
            "Set AWS_ENDPOINT_URL=http://localhost:4566 to use Floci, or set "
            "DEMO_CONFIRM_REAL_AWS=1 to explicitly confirm you want to run against "
            "a real (sandbox) AWS account. See SANDBOX_SETUP.md first."
        )

    print(f"[aws_clients] DEMO_CONFIRM_REAL_AWS=1 set — using REAL AWS client for {service_name}")
    return boto3.client(service_name)
