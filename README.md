# Daily Stock Price Alert Bot

Watches NVDA, DRAM, MU, SNDK, HIVE, WULF every trading day and emails you a
summary — flagging anything that moved more than 3% — automatically, for free,
using GitHub Actions.

## How it works

1. `stock_alert.py` pulls the latest close and previous close for each ticker
   using `yfinance` (no API key needed).
2. It calculates the daily % change for each stock.
3. It emails you a summary. If any stock crossed the ±3% threshold, those are
   highlighted at the top.
4. GitHub Actions runs this automatically every weekday after market close —
   no server, no laptop needed to stay on.

## Setup (10 minutes)

### 1. Create a GitHub repo
Push this folder to a new **public or private** GitHub repository.

### 2. Create a Gmail App Password
(Don't use your real Gmail password — Google blocks that for scripts.)

1. Go to https://myaccount.google.com/apppasswords
2. Generate an app password for "Mail"
3. Copy the 16-character password it gives you

*(No Gmail? Any SMTP provider works — just change `SMTP_SERVER`/`SMTP_PORT`
in `stock_alert.py`.)*

### 3. Add GitHub Secrets
In your repo: **Settings → Secrets and variables → Actions → New repository secret**

Add three secrets:
| Name | Value |
|---|---|
| `SENDER_EMAIL` | the Gmail address sending the alert |
| `SENDER_PASSWORD` | the 16-character app password from step 2 |
| `RECIPIENT_EMAIL` | the email address you want alerts sent to |

### 4. Test it
Go to the **Actions** tab in your repo → "Daily Stock Price Check" →
**Run workflow** (manual trigger button). Check your email a minute later.

### 5. Let it run
Once secrets are set, it runs automatically every weekday at 5:35 PM ET
(right after market close). No further action needed.

## Customizing

- **Change tickers:** edit the `TICKERS` list in `stock_alert.py`
- **Change threshold:** edit `THRESHOLD_PCT` (currently 3.0)
- **Change run time:** edit the `cron` line in
  `.github/workflows/daily-check.yml` (times are in UTC)
- **Only email on big movers, not daily summary:** set
  `ALWAYS_SEND_SUMMARY = False`

## Running locally (optional, for testing)

```bash
pip install -r requirements.txt
export SENDER_EMAIL="you@gmail.com"
export SENDER_PASSWORD="your-app-password"
export RECIPIENT_EMAIL="you@gmail.com"
python stock_alert.py
```

If you don't set the environment variables, it just prints the report to
your terminal instead of emailing — handy for testing the logic.
