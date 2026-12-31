# Stock scanner

A small bot that checks the stocks you choose after the US market closes and emails you a summary, with big moves at the top. It runs free on GitHub Actions, so there is no server to look after.

**About this project:** a personal side project I built for fun. It's free and isn't monetized.

You pick the tickers. If you don't, it watches SPY, a fund that tracks the S&P 500.

```
🚨 1 stock(s) moved more than 3.0% today:

📈 AAA: +4.20%  ($100.0 → $104.2)

Full daily summary:
  AAA: +4.20%  ($100.0 → $104.2)
  BBB: -1.00%  ($50.0 → $49.5)
```

*Example output with made-up tickers and prices.*

> For information and learning only. This is not financial advice. Prices come from Yahoo Finance and can be late, missing or wrong.

## Try it on your computer

You need Python 3.11 or newer. No account or API key is needed.

```sh
git clone https://github.com/jhyunpark05/Stockscanner.git
cd Stockscanner
pip install -r requirements.txt
python stock_alert.py AAPL MSFT
```

With no email settings, it prints the report instead of sending it.

## Get it by email every weekday

1. **Fork this repo**, then open the **Actions** tab in your copy and turn workflows on. If "Daily Stock Price Check" shows as disabled, enable it.
2. **Choose your stocks.** Go to **Settings → Secrets and variables → Actions → Variables** and add a variable named `TICKERS`, for example `AAPL, MSFT, QQQ`.
3. **Make a Gmail app password** at [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords). Your normal password won't work, and you should never put it here.
4. **Add three secrets** on the **Secrets** tab of that same settings page:

   | Name | Value |
   |---|---|
   | `SENDER_EMAIL` | The Gmail address that sends the alert |
   | `SENDER_PASSWORD` | The app password from step 3 |
   | `RECIPIENT_EMAIL` | Where the alert should go |

5. **Test it.** Go to **Actions → Daily Stock Price Check → Run workflow**. You can type different tickers there for a one-time check.

In a public repo, anyone can read the run logs, and the logs show your tickers. A fork of a public repo can't be made private, so if you mind, copy this one into a new private repo with GitHub's **Import repository** instead of forking.

### Choosing stocks

The first of these that is set wins:

| Where | Good for |
|---|---|
| Command line: `python stock_alert.py AAPL MSFT` | A quick check on your computer |
| **Run workflow** box on GitHub | A one-time check |
| `TICKERS` variable | Your everyday list |
| Nothing set | Watches SPY |

Use Yahoo Finance symbols, such as `BRK-B` or `^GSPC`.

### Other settings

- **What counts as a big move:** `THRESHOLD_PCT` in `stock_alert.py` (3% to start)
- **Email only on big moves:** set `ALWAYS_SEND_SUMMARY = False`
- **Time of day:** the `cron` line in `.github/workflows/daily-check.yml`. It is set to 21:35 UTC, which is 5:35 PM Eastern in summer and 4:35 PM in winter.

## Product notes

**Problem:** Following a few stocks usually means opening an app many times a day, when one look after the close would do.

**Who it's for:** Someone with a short watchlist who wants one calm update a day.

**Goals:** one email per trading day, big moves first, no cost, nothing to maintain.

**Not goals:** live prices, buy or sell signals, or placing trades.

### Key decisions

| Decision | Why | What it costs |
|---|---|---|
| One check after the close | Shows the finished day, not every wobble | Not useful for day trading |
| You choose the tickers, with SPY as the default | Works for anyone without editing code, and suggests no single company | One setup step for a personal list |
| Full summary, with big moves on top | You know it ran, even on a quiet day | An email every weekday unless you turn it off |
| GitHub Actions instead of a server | Free, and nothing to keep running | Runs can start late |
| `yfinance` for prices | No API key or sign-up | Unofficial, so it can break without notice |
| Email login kept in GitHub Secrets | Passwords never sit in the code | More setup than a config file |

### Background research

- **Big moves pull people in.** [Barber and Odean (2008)](https://ideas.repec.org/a/oup/rfinst/v21y2008i2p785-818.html) found that individual investors are net buyers of attention-grabbing stocks, including those with extreme one-day returns. An alert like this one can add to that pull. It reports the move and never suggests a trade.
- **Schedules aren't exact.** [GitHub's docs](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) say scheduled runs can be delayed when demand is high, and that public repos with no activity for 60 days have schedules turned off.

### What I'd measure

- Trading days with a report delivered
- Tickers that came back with an error
- Whether people keep the daily summary or switch to big moves only

### Known limits

- It doesn't know about market holidays, so a holiday email repeats the last trading day.
- One failed price lookup is reported in the email but not retried.

## Tests

```sh
python -m unittest discover tests
```

These cover ticker input and the report layout. They don't call Yahoo.

## Credits and license

Code is under the [MIT License](LICENSE). Price data is not covered by it. Data comes through [yfinance](https://github.com/ranaroussi/yfinance), which isn't affiliated with Yahoo and notes that the Yahoo Finance API is meant for personal use. Check Yahoo's terms before using this for anything else.
