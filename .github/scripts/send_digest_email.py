#!/usr/bin/env python3
"""Render and send the latest 'The LLM Pulse' issue via Gmail SMTP."""

from __future__ import annotations

import argparse
from email.message import EmailMessage
import html
import json
import os
import pathlib
import smtplib
import ssl
import sys


def build_email(issue: dict, digest_url: str) -> tuple[str, str, str]:
    issue_num = issue.get("issue_number", "")
    date_label = issue.get("date_label", issue.get("id", ""))
    window = issue.get("window", "")
    read_time = issue.get("read_time", "")
    vibe_check = issue.get("vibe_check", [])
    sections = issue.get("sections", [])

    subject = f"[The LLM Pulse] Issue #{issue_num} — {date_label}"

    # Plain-text version
    text_lines = [
        f"The LLM Pulse — Issue #{issue_num} ({date_label})",
        f"Window: {window} | {read_time}",
        f"Read the full interactive digest: {digest_url}",
        "",
        "VIBE CHECK — 30-SECOND BRIEF",
        "-" * 32,
    ]
    for item in vibe_check:
        text_lines.append(f"- {item.get('lead', '')} {item.get('text', '')}")

    for sec in sections:
        text_lines.extend(["", sec.get("title", "").upper(), "-" * 32])
        for it in sec.get("items", []):
            text_lines.append(f"* {it.get('title', '')}")
            if it.get("hook"):
                text_lines.append(f"  {it['hook']}")
            links = it.get("links") or []
            if links:
                link_str = " | ".join(
                    f"{lnk.get('label', 'Link')}: {lnk.get('url', '')}" for lnk in links
                )
                text_lines.append(f"  {link_str}")

    text_lines.extend(["", f"Full write-ups & topic primers: {digest_url}"])
    plain_body = "\n".join(text_lines)

    # HTML version
    esc = html.escape
    vibe_html = "".join(
        f"<li style='margin:0 0 8px 0;'><strong>{esc(v.get('lead', ''))}</strong> "
        f"{esc(v.get('text', ''))}</li>"
        for v in vibe_check
    )

    sections_html_parts = []
    for sec in sections:
        items_html = []
        for it in sec.get("items", []):
            badge = esc(it.get("badge", ""))
            title = esc(it.get("title", ""))
            hook = esc(it.get("hook", ""))
            links = it.get("links") or []
            links_html = " &nbsp;·&nbsp; ".join(
                f"<a href='{esc(lnk.get('url', ''))}' style='color:#2563eb;text-decoration:none;'>"
                f"{esc(lnk.get('label', 'Link'))} ↗</a>"
                for lnk in links
            )
            items_html.append(
                "<div style='padding:12px 14px;margin:0 0 10px 0;background:#ffffff;"
                "border:1px solid #e6e2d8;border-radius:10px;'>"
                + (
                    f"<div style='font-size:11px;font-weight:600;color:#4338ca;margin-bottom:4px;'>{badge}</div>"
                    if badge
                    else ""
                )
                + f"<div style='font-size:15px;font-weight:700;color:#1c1917;line-height:1.35;'>{title}</div>"
                + f"<div style='font-size:14px;color:#44403c;margin:6px 0 0 0;line-height:1.5;'>{hook}</div>"
                + (
                    f"<div style='font-size:12px;margin-top:8px;'>{links_html}</div>"
                    if links_html
                    else ""
                )
                + "</div>"
            )
        sections_html_parts.append(
            f"<h2 style='font-size:17px;color:#1c1917;margin:24px 0 10px 0;"
            f"border-bottom:1px solid #e6e2d8;padding-bottom:6px;'>{esc(sec.get('title', ''))}</h2>"
            + "".join(items_html)
        )

    html_body = f"""<!DOCTYPE html>
<html>
<body style="margin:0;padding:0;background:#faf9f6;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;color:#1c1917;">
  <div style="max-width:640px;margin:0 auto;padding:24px 16px;">
    <div style="font-size:12px;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:#2563eb;">
      The LLM Pulse · Issue #{esc(str(issue_num))}
    </div>
    <h1 style="margin:6px 0 6px 0;font-size:24px;line-height:1.25;color:#1c1917;">
      New Digest Published — {esc(date_label)}
    </h1>
    <div style="font-size:13px;color:#78716c;margin-bottom:18px;">
      Window: {esc(window)} &nbsp;·&nbsp; {esc(read_time)}
    </div>

    <div style="margin-bottom:22px;">
      <a href="{esc(digest_url)}"
         style="display:inline-block;padding:11px 18px;background:#2563eb;color:#ffffff;font-weight:600;font-size:14px;text-decoration:none;border-radius:8px;">
        Read Full Interactive Digest ↗
      </a>
    </div>

    <div style="background:#f6f8fc;border:1px solid #dbe4f3;border-radius:10px;padding:14px 16px;margin-bottom:20px;">
      <div style="font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;color:#1e3a8a;margin-bottom:8px;">
        Vibe Check — 30-Second Brief
      </div>
      <ul style="margin:0;padding-left:18px;font-size:14px;color:#1c1917;line-height:1.55;">
        {vibe_html}
      </ul>
    </div>

    {''.join(sections_html_parts)}

    <div style="margin-top:26px;padding-top:14px;border-top:1px solid #e6e2d8;font-size:12px;color:#78716c;">
      Full topic primers &amp; technical write-ups at
      <a href="{esc(digest_url)}" style="color:#2563eb;">{esc(digest_url)}</a>
    </div>
  </div>
</body>
</html>
"""
    return subject, plain_body, html_body


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Render email and print summary without sending.")
    args = parser.parse_args()

    issues_path = pathlib.Path("issues.json")
    data = json.loads(issues_path.read_text(encoding="utf-8"))
    issue = data["issues"][0]
    digest_url = os.environ.get("DIGEST_URL", "https://srangrej.github.io/llm-pulse/")

    subject, plain_body, html_body = build_email(issue, digest_url)

    if args.dry_run:
        print("SUBJECT:", subject)
        print("PLAIN_LEN:", len(plain_body), "HTML_LEN:", len(html_body))
        print("\n--- PLAIN PREVIEW ---\n")
        print(plain_body[:900])
        return 0

    sender = os.environ.get("GMAIL_ADDRESS", "").strip()
    password = os.environ.get("GMAIL_APP_PASSWORD", "").strip()
    recipient = os.environ.get("NOTIFY_TO_EMAIL", "").strip() or sender

    if not sender or not password:
        print(
            "Skipping email: GMAIL_ADDRESS and/or GMAIL_APP_PASSWORD secrets are not configured.",
            file=sys.stderr,
        )
        return 1

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = f"The LLM Pulse <{sender}>"
    msg["To"] = recipient
    msg.set_content(plain_body)
    msg.add_alternative(html_body, subtype="html")

    smtp_host = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.environ.get("SMTP_PORT", "465"))

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(smtp_host, smtp_port, context=context) as server:
        server.login(sender, password)
        server.send_message(msg)

    print(f"Sent '{subject}' to {recipient}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
