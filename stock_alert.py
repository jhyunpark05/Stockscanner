#!/usr/bin/env python3
"""
Daily Stock Price Change Alert Bot
------------------------------------
Checks a list of tickers for their daily % price change and emails you
a summary if any stock moves beyond a set threshold.

Choose the tickers in one of these ways (the first one found wins):
  1. On the command line:      python stock_alert.py AAPL MSFT
  2. In a TICKERS variable:    TICKERS="AAPL, MSFT" python stock_alert.py
  3. Neither:                  it watches SPY

Runs via GitHub Actions on a daily schedule (see .github/workflows/daily-check.yml)
"""

import os
import re
import smtplib
import ssl
import sys
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import yfinance as yf

# ----------------------------
# CONFIG — edit these as you like
# ----------------------------
DEFAULT_TICKERS = ["SPY"]  # used only when no tickers are given
THRESHOLD_PCT = 3.0  # only alert if a stock moves more than this % in a day
ALWAYS_SEND_SUMMARY = True  # if True, emails a full daily summary even with no big movers

# Email settings pulled from environment variables (set as GitHub Secrets)
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465
SENDER_EMAIL = os.environ.get("SENDER_EMAIL")
SENDER_PASSWORD = os.environ.get("SENDER_PASSWORD")  # Gmail App Password, not your real password
RECIPIENT_EMAIL = os.environ.get("RECIPIENT_EMAIL")


def parse_tickers(text):
    """Turn "aapl, msft  brk-b" into ["AAPL", "MSFT", "BRK-B"], without repeats."""
    tickers = []
    for raw in re.split(r"[,\s]+", text.strip()):
        ticker = raw.upper()
        if not ticker:
            continue
        # Letters and digits, plus the symbols Yahoo uses: BRK-B, ^GSPC, EURUSD=X, 7203.T
        if not re.fullmatch(r"\^?[A-Z0-9][A-Z0-9.=-]{0,14}", ticker):
            raise ValueError(f"'{raw}' doesn't look like a ticker symbol.")
        if ticker not in tickers:
            tickers.append(ticker)
    return tickers


def choose_tickers(args, env):
    """Command line first, then the TICKERS variable, then the default."""
    return parse_tickers(" ".join(args)) or parse_tickers(env.get("TICKERS", "")) or DEFAULT_TICKERS


def get_price_changes(tickers):
    """Fetch current day % change for each ticker."""
    results = []
    for ticker in tickers:
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="2d")
            if len(hist) < 2:
                results.append({"ticker": ticker, "error": "Not enough data"})
                continue

            prev_close = hist["Close"].iloc[-2]
            current_close = hist["Close"].iloc[-1]
            pct_change = ((current_close - prev_close) / prev_close) * 100

            results.append({
                "ticker": ticker,
                "prev_close": round(prev_close, 2),
                "current_close": round(current_close, 2),
                "pct_change": round(pct_change, 2),
            })
        except Exception as e:
            results.append({"ticker": ticker, "error": str(e)})
    return results


def build_email_body(results):
    """Build a plain-text email summary, highlighting big movers."""
    lines = []
    movers = [r for r in results if "pct_change" in r and abs(r["pct_change"]) >= THRESHOLD_PCT]

    if movers:
        lines.append(f"🚨 {len(movers)} stock(s) moved more than {THRESHOLD_PCT}% today:\n")
        for r in movers:
            arrow = "📈" if r["pct_change"] > 0 else "📉"
            lines.append(
                f"{arrow} {r['ticker']}: {r['pct_change']:+.2f}%  "
                f"(${r['prev_close']} → ${r['current_close']})"
            )
        lines.append("")

    lines.append("Full daily summary:")
    for r in results:
        if "error" in r:
            lines.append(f"  {r['ticker']}: ⚠️ {r['error']}")
        else:
            lines.append(
                f"  {r['ticker']}: {r['pct_change']:+.2f}%  "
                f"(${r['prev_close']} → ${r['current_close']})"
            )

    return "\n".join(lines)


def send_email(subject, body):
    msg = MIMEMultipart()
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECIPIENT_EMAIL
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=context) as server:
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, RECIPIENT_EMAIL, msg.as_string())


def main():
    try:
        tickers = choose_tickers(sys.argv[1:], os.environ)
    except ValueError as e:
        sys.exit(f"{e} Separate tickers with commas or spaces, like: AAPL, MSFT")

    results = get_price_changes(tickers)
    movers = [r for r in results if "pct_change" in r and abs(r["pct_change"]) >= THRESHOLD_PCT]

    if not movers and not ALWAYS_SEND_SUMMARY:
        print("No significant movers today. No email sent.")
        return

    body = build_email_body(results)
    subject = (
        f"📊 Stock Alert: {len(movers)} mover(s) today"
        if movers
        else "📊 Daily Stock Summary (no big movers)"
    )

    if not SENDER_EMAIL or not SENDER_PASSWORD or not RECIPIENT_EMAIL:
        print("Email credentials not set — printing report instead:\n")
        print(subject)
        print(body)
        return

    send_email(subject, body)
    print("Email sent successfully.")
    print(body)


if __name__ == "__main__":
    main()
