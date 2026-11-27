import os
import smtplib
from datetime import datetime, timezone, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

import markdown
from google import genai
from google.genai import types


IST = timezone(timedelta(hours=5, minutes=30))


def load_resume_profile() -> str:
    profile_path = Path(__file__).resolve().parent.parent / "resume_profile.md"
    return profile_path.read_text(encoding="utf-8")


def search_jobs(resume_profile: str, date_str: str) -> str:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

    prompt = f"""You are a career assistant for Golla Sathish. Today's date is {date_str} (IST).

Candidate Profile:
{resume_profile}

Task:
Use Google Search to find real, active, entry-level / fresher (0-2 years) job openings in India (Bengaluru, Hyderabad, or Remote India) posted in the LAST 24 HOURS for:
1. Data Scientist
2. Machine Learning / AI Engineering (including GenAI / LLM / Junior AI Engineer / Graduate Trainee)

Rules:
- Only include roles that are genuinely entry-level, fresher-friendly, or 0-2 years experience.
- Verify real company names, role titles, locations, and official application/listing URLs from search results.
- For each job, clearly state whether it's a direct match with `Updated_Resume_12_11_2026.pdf` or what specific tailoring is needed.
- Follow this EXACT clean Markdown format (using bold labels and `---` horizontal divider lines).
- Do NOT include COMPANY INTERNSHIP, VERIFICATION NOTES, or PRIORITY sections.

Format:
# JOB SEARCH — {date_str.upper()}
**VERIFIED NEW-TO-YOU OPENINGS:** <COUNT>

---

## DATA SCIENTIST

### 1) <Company> — <Role Title>
- **Action:** <Apply with `Updated_Resume_12_11_2026.pdf` OR **Tailor** `Updated_Resume_12_11_2026.pdf` — specific tailoring tip>
- **Location / Work Mode:** <City, State — On-site/Hybrid/Remote>
- **Experience:** <Experience requirement>
- **Role Summary:** <1-2 sentence summary>
- **Required Skills:** <Key required skills>
- **Candidate Fit:** **<GOOD / MODERATE / STRETCH>.** <Brief alignment and any gaps>
- **Official Search Listing:** [<Source Name>](<URL>)

---

## MACHINE LEARNING / AI ENGINEERING — FULL-TIME
(Continue numbering cleanly with `---` between each job.)
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[types.Tool(google_search=types.GoogleSearch())],
            temperature=0.2,
        ),
    )
    return response.text or "No job listings returned in this run."


def send_email(subject: str, md_body: str) -> None:
    gmail_user = os.environ["GMAIL_USER"]
    gmail_app_password = os.environ["GMAIL_APP_PASSWORD"]
    recipient = os.environ.get("RECIPIENT_EMAIL") or "gollasatheesh95@gmail.com"

    html_content = markdown.markdown(md_body, extensions=["extra"])
    styled_html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; line-height: 1.6; color: #1f2937; max-width: 720px; margin: 0 auto; padding: 16px; }}
  h1 {{ font-size: 20px; color: #111827; margin-bottom: 4px; }}
  h2 {{ font-size: 16px; color: #1d4ed8; margin-top: 24px; border-bottom: 2px solid #e5e7eb; padding-bottom: 4px; }}
  h3 {{ font-size: 15px; color: #111827; margin-top: 16px; margin-bottom: 6px; }}
  hr {{ border: none; border-top: 1px solid #d1d5db; margin: 16px 0; }}
  ul {{ padding-left: 20px; margin: 6px 0; }}
  li {{ margin-bottom: 4px; }}
  a {{ color: #2563eb; text-decoration: none; }}
</style>
</head>
<body>
{html_content}
</body>
</html>"""

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = gmail_user
    msg["To"] = recipient

    msg.attach(MIMEText(md_body, "plain", "utf-8"))
    msg.attach(MIMEText(styled_html, "html", "utf-8"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(gmail_user, gmail_app_password)
        server.sendmail(gmail_user, [recipient], msg.as_string())


def main() -> None:
    now_ist = datetime.now(IST)
    date_str = now_ist.strftime("%d %B %Y")
    profile = load_resume_profile()
    report_md = search_jobs(profile, date_str)
    subject = f"JOB SEARCH — {date_str.upper()}"
    send_email(subject, report_md)
    print(f"Sent job search report for {date_str} to {os.environ.get('RECIPIENT_EMAIL') or 'gollasatheesh95@gmail.com'}.")


if __name__ == "__main__":
    main()
