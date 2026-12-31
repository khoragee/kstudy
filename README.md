# KStudy

**Go offline. Your work keeps moving.** KStudy is a personal agent on Telegram that covers your jobs while you're away. It has to prove it can do a job before it's allowed to touch it.

Built for Fly.io Hack-mas 2026. Live demo: https://kstudy-standin-cauwf.sprites.app

## What it does

1. You tell a Telegram bot your jobs in plain words. Each one becomes a page in a Box folder.
2. You run a **fire drill**. A second, separate Sprite plays your stand-in. It gets only the Box folder, not your chats, and tries each job.
3. When it gets stuck, it asks one question. Your answer goes on the page and it tries again.
4. Three passes in a row clears a job. You can then let KStudy do a cleared job itself while you're away.
5. When you're back, it reports what it did, what it refused and why.

## Commands

| Command | What it does |
|---|---|
| plain text | Adds your jobs. Each becomes a page in Box |
| `/jobs` | Shows every job and its score |
| `/drill` | Runs the fire drill |
| `/skip` | Skips the current question |
| `/edit 2 new text` | Rewrites a job |
| `/draft 1` | Shows what it would post, for you to approve |
| `/auto 1 mon 10:00` | Lets it do a cleared job on schedule |
| `/away` and `/back` | Goes offline, then reports what it did and refused |
| `/wrong 1` | Takes away its permission until it passes again |
| `/delete 2` | Forgets a job |

The bot belongs to one person. Anyone else who messages it gets a link to the web demo.

## Why two Sprites

| | `kstudy-main` | `kstudy-standin` |
|---|---|---|
| Box connector | yes | yes |
| OpenRouter connector | yes | yes |
| Telegram connector | yes | **refused by the connector's access policy** |
| Your chats and past answers | yes | no |

The stand-in can read the handover and think, but it can't message anyone as you. Box, OpenRouter and Telegram keys stay in Fly's gateway. The one secret on the Sprites is a password the two use to talk to each other.

## Why Box

The Box folder is the product. It's what a real person would open if you disappeared, so KStudy tests that folder and nothing else:

- One page per job, updated as gaps are filled
- If a page mentions a file that isn't in the folder, or a folder that's empty, the job fails
- Drill reports, receipts and return briefs are filed there too

## How it avoids fooling itself

- The AI can't just say it passed. Every step must quote the page, and the code checks that the quote is really there.
- A failed judgement gets a second look, and two out of three decides. A missing file always fails.
- Editing a page resets its score to zero.
- Before acting, KStudy checks the job once more. If that fails, it doesn't act.
- Messages that look like passwords or keys aren't saved.

## The web demo

The chat at the top of the page replays real messages from 31 December 2026. In the drill box, each example's first real result is saved and labelled as saved. Any other note runs live, up to a daily limit. Missing files are caught without using the AI.

## Limits

- It can do one kind of job by itself: posting a prepared text file from Box to one linked Telegram group. Everything else goes to your human cover.
- The stand-in is an AI model and can misjudge a page.
- Scheduled jobs only run while the bot process is running.
- The connector can reach the whole Box account, so use a separate account for it.

## Run it

You need a Fly.io account and three Sprites connectors: Box, OpenRouter, and a Custom API connector for `https://api.telegram.org` with URL path authentication and the template `/bot{token}`.

Give Box and OpenRouter the name prefix `kstudy`, and Telegram the prefix `kstudy-main`.

```
fly sprites create -o ORG kstudy-main
fly sprites create -o ORG kstudy-standin
fly sprites file push -o ORG -s kstudy-main kstudy.py /home/sprite/kstudy.py
fly sprites file push -o ORG -s kstudy-standin kstudy.py /home/sprite/kstudy.py
fly sprites file push -o ORG -s kstudy-standin demo.html /home/sprite/demo.html
```

Start the stand-in as a service, with a random password of 16 or more characters:

```
fly sprites services register -o ORG kstudy-standin http --port 8080 --cwd /home/sprite --env KSTUDY_SECRET=PASSWORD -- python3 /home/sprite/kstudy.py standin
fly sprites config update -o ORG kstudy-standin --url-auth public
```

Then on `kstudy-main`:

```
export KSTUDY_SECRET=PASSWORD
export KSTUDY_STANDIN_URL=https://YOUR-STANDIN.sprites.app
python3 kstudy.py check
python3 kstudy.py
```

Send the `/start` code it prints to your bot. That locks the bot to you.

## Test

`python3 test_kstudy.py` runs the whole flow against fake Box, Telegram and AI services. No accounts or packages needed.

## Files

- `kstudy.py`: the bot, the stand-in and the demo server (Python standard library only)
- `demo.html`: the web demo
- `test_kstudy.py`: the tests

Built with Claude.
