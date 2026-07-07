#!/usr/bin/env python3
"""Upload a rendered chart to Slack as a threaded reply.

The reference Slack MCP posts text but can't upload files, so this covers the
image. Claude calls it after flint-chart renders a PNG.

Usage:
  python scripts/slack_upload.py <png_path> <thread_ts> "<comment>"

Reads SLACK_BOT_TOKEN and METRIC_MATE_CHANNEL from the environment (.env).
Needs the files:write scope. Exits non-zero on failure.
"""
# ponytail: stdlib only, no slack_sdk. Slack's 3-step external upload flow.
import json
import os
import sys
import urllib.parse
import urllib.request

API = "https://slack.com/api/"


def _post(method, token, payload):
    req = urllib.request.Request(
        API + method,
        data=urllib.parse.urlencode(payload).encode(),
        headers={"Authorization": f"Bearer {token}"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.loads(r.read())
    if not body.get("ok"):
        sys.exit(f"Slack {method} failed: {body.get('error', body)}")
    return body


def upload(png_path, thread_ts, comment, token, channel):
    size = os.path.getsize(png_path)
    filename = os.path.basename(png_path)

    up = _post("files.getUploadURLExternal", token,
               {"filename": filename, "length": size})

    with open(png_path, "rb") as f:
        urllib.request.urlopen(
            urllib.request.Request(up["upload_url"], data=f.read(), method="POST"),
            timeout=60,
        )

    _post("files.completeUploadExternal", token, {
        "files": json.dumps([{"id": up["file_id"], "title": filename}]),
        "channel_id": channel,
        "thread_ts": thread_ts,
        "initial_comment": comment,
    })
    return filename


def main(argv):
    if len(argv) != 4:
        sys.exit(__doc__)
    png_path, thread_ts, comment = argv[1], argv[2], argv[3]
    filename = upload(
        png_path, thread_ts, comment,
        os.environ["SLACK_BOT_TOKEN"], os.environ["METRIC_MATE_CHANNEL"],
    )
    print(f"uploaded {filename} to thread {thread_ts}")


if __name__ == "__main__":
    main(sys.argv)
