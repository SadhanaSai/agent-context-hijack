# Setting Up the Sandbox AWS Account

This demo intentionally gives a Lambda role permission to create IAM users
and attach `AdministratorAccess` — that's the vulnerability being
demonstrated. Never run it against an account that has anything else in it.
Treat the sandbox account as burnable.

## 1. Create a dedicated account

- If you have AWS Organizations: **Add an account** and name it something
  obvious like `defcon-demo-sandbox`. It inherits no resources from your
  other accounts.
- If you don't: sign up for a brand-new standalone AWS account with an email
  alias you don't use anywhere else. Do not reuse an account that has
  production resources, billing history you care about, or org-wide SCPs
  you might accidentally rely on for safety.

## 2. Put a cost ceiling on it immediately

- AWS Billing console → **Budgets** → create a budget (e.g. $5/month) with
  an email alert at 80% and 100%. This demo only creates IAM resources
  (free) and reads a small S3 object, so any real spend means something
  unexpected is happening.

## 3. Lock down root, use a separate admin user for setup

- Enable MFA on the account's root user, then stop using root entirely.
- Create one IAM admin user (console + programmatic access) for you to run
  `iam_roles.py` / `teardown.py` from. Don't give the demo's own Lambda role
  broader permissions than what's in `iam_roles.py` — it already has exactly
  what the PoC needs (`s3:GetObject`, `iam:CreateUser`,
  `iam:AttachUserPolicy`, plus CloudWatch Logs).

## 4. Pick and lock a single region

- Export it once so every script and the CloudTrail trail you review are
  consistent, e.g.:
  ```bash
  export AWS_DEFAULT_REGION=us-east-1
  ```
- This keeps the CloudTrail story clean for the recording — you won't be
  hunting across regions for the events.

## 5. Run the demo against the real account

Everything defaults to Floci (see the main README/plan) unless you
explicitly opt in to real AWS:

```bash
unset AWS_ENDPOINT_URL
export DEMO_CONFIRM_REAL_AWS=1
python iam_roles.py
# ... deploy the Lambda + Bedrock agent, run the actual demo/recording ...
python teardown.py
```

Run `teardown.py` immediately after you've captured what you need. It
deletes anything with the `defcon-demo-` prefix (roles, inline policies, and
any IAM user the demo created) and is safe to re-run.

## 6. After the talk

- Re-run `teardown.py` once more to be sure.
- If the account was created solely for this talk, close/suspend it rather
  than leaving it around with standing IAM-escalation capability in it.
