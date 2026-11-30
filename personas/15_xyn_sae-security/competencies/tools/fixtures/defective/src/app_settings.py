# Synthetic settings module. Contains deliberately FAKE example credentials.
# These values are not real and were never valid; rotate anyway if you copy them.

AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"          # AWS docs example id
password = "hunter2Prod!"                            # hard-coded password
slack_webhook = "https://hooks.slack.com/services/T000B00000/B000C00000/placeholder"
GITHUB_PAT = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
STRIPE = "sk_live_" + "51HxQmTypicalExampleFake9A0B"
GOOGLE = "AIza" + "SyA1234567890123456789012345678901234"

def build_jwt():
    return "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJmaXh0dXJlIn0.abcdefghijklmnopqrstuvwxyz123"
