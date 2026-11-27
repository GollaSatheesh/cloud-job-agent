# Cloud Job Search Agent (GitHub Actions)

Runs automatically in the cloud at **11:30 AM IST** and **6:30 PM IST** every day—even when your laptop is closed—and emails formatted job matches to `gollasatheesh95@gmail.com`.

## Setup (3 Steps)

1. **Push this folder to a private GitHub repository.**
2. In your GitHub repo, go to **Settings → Secrets and variables → Actions → New repository secret** and add:
   - `GEMINI_API_KEY`: Your Google AI Studio / Gemini API key (`https://aistudio.google.com/apikey`).
   - `GMAIL_USER`: The Gmail address sending the email (e.g., `mailforediting5@gmail.com`).
   - `GMAIL_APP_PASSWORD`: A 16-character Google App Password (from Google Account → Security → 2-Step Verification → App passwords).
   - `RECIPIENT_EMAIL`: `gollasatheesh95@gmail.com`
3. Go to the **Actions** tab in GitHub, select **Daily Job Search Agent**, and click **Run workflow** to test it immediately!
