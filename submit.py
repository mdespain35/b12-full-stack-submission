import json
import hmac
import hashlib
import urllib.request
from datetime import datetime, timezone

SIGNING_SECRET = b"hello-there-from-b12"
URL = "https://b12.io/apply/submission"


def iso_timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def canonical_json(data: dict) -> bytes:
    return json.dumps(
        data,
        separators=(",", ":"),
        sort_keys=True,
        ensure_ascii=False,
    ).encode("utf-8")


def sign(body: bytes) -> str:
    digest = hmac.new(SIGNING_SECRET, body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def main():
    payload = {
        "timestamp": iso_timestamp(),
        "name": "Michael De Spain",
        "email": "mdespain35@gmail.com",
        "resume_link": "https://drive.google.com/file/d/1xfJbAIf9cSF2FjvIZFB9FolyGXnvFC4d/view?usp=sharing",
        "repository_link": "https://github.com/mdespain35/b12-full-stack-submission",
        "action_run_link": "https://github.com/mdespain35/b12-full-stack-submission/actions/runs/21603428706",
    }

    body = canonical_json(payload)
    signature = sign(body)

    request = urllib.request.Request(
        URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "X-Signature-256": signature,
        },
        method="POST",
    )

    with urllib.request.urlopen(request) as response:
        response_body = response.read().decode("utf-8")
        print(response_body)

        data = json.loads(response_body)
        if "receipt" in data:
            print(f"Receipt: {data['receipt']}")


if __name__ == "__main__":
    main()
