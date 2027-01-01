# KStudy

**Go offline. Your work keeps moving.** KStudy is a personal agent on Telegram that covers your jobs while you're away. It has to prove it can do a job before it's allowed to touch it.

Built for Fly.io Hack-mas 2026.

## Try it

- **On Telegram:** [@kstudyybot](https://t.me/kstudyybot). Tap an example, or send a note about a job as if you were handing it over. It runs the same test KStudy has to pass.
- **On the web:** https://kstudybot.vercel.app, a short address for the `kstudy-standin` Sprite, which serves the page and runs the drills.

The bot works for one owner, so visitors can't give it jobs. They get the test only, with a made-up Box folder.

## What it does

You talk to it in plain English on Telegram:

> **You, 1:32 AM:** I'm off till 9am, post the weekly update today at 2am
>
> **KStudy:** Here's my plan. You're offline from now until 09:00. I'll post to Kstudy test at 02:00: "This week KStudy learned to test itself..." `[Yes, go]` `[No, cancel]`
>
> **KStudy, in the group at 2:00 AM:** This week KStudy learned to test itself, plan from plain English and run without my PC.

That is shortened from a real run on 1 January 2027.

1. **Tell it your jobs.** Each one becomes a page in a Box folder.
2. **It tests itself.** A second, separate Sprite plays your stand-in. It gets only the Box folder, not your chats, and tries each job. Nobody has to start this.
3. **It asks when it's stuck.** One question at a time. Your answer goes on the page and it tries again.
4. **It covers for you.** Three passes in a row clears a job. You approve the plan, and it checks the job once more right before it acts.
5. **It reports back** when you said you'd return: what it did, what it refused and why.

It also warns you within a day of a scheduled job if something is wrong, such as an old draft. If a job comes due while you're around, it asks first.

## Commands

Plain English covers most of it. These are there if you want them.

| Command | What it does |
|---|---|
| `/jobs` | Shows every job and its score |
| `/drill` | Runs a fire drill right now |
| `/skip` | Skips the current question |
| `/edit 2 new text` | Rewrites a job |
| `/draft 1` | Shows what it would post, for you to approve |
| `/auto 1 mon 10:00` | Lets it do a cleared job every week |
| `/away` and `/back` | Goes offline, then reports what it did and refused |
| `/wrong 1` | Takes away its permission until it passes again |
| `/delete 2` | Forgets a job |

These work for the bot's owner only. Visitors get the test described in [Try it](#try-it), with a daily limit. Nothing they send can reach the owner's jobs, files, schedule or group.

## Built to sleep

`kstudy-main` doesn't need to stay awake to wait for you.

- Telegram messages arrive by webhook, and the request wakes the Sprite.
- A Sprites automation wakes it every 15 minutes to look for work.
- Before any work it takes a keep-awake lease, and lets go when the queue is empty.
- Messages are written to disk before Telegram is told they arrived, so a sleep or crash doesn't lose them.
- Its own tests are capped at 10 a day, to stay inside free AI limits.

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

The chat at the top of the page replays real messages from 1 January 2027. In the drill box, each example's first real result is saved and labelled as saved. Any other note runs live, up to a daily limit. Missing files are caught without using the AI.

## Limits

- It can do one kind of job by itself: posting a prepared text file from Box to one linked Telegram group. Everything else goes to your human cover.
- The stand-in is an AI model and can misjudge a page.
- It wakes every 15 minutes, so a job can start up to 15 minutes after its set time. More than an hour late, it leaves the job for you.
- Commands in plain English depend on the AI model answering. `/auto` and `/away` work without that step.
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

Then set up `kstudy-main`. Open a console on it once to check the connectors and link your Telegram account:

```
export KSTUDY_SECRET=PASSWORD
export KSTUDY_STANDIN_URL=https://YOUR-STANDIN.sprites.app
python3 kstudy.py check
python3 kstudy.py
```

Send the `/start` code it prints to your bot. That locks the bot to you. Stop it with Ctrl+C, then run it as a service that can sleep:

```
fly sprites config update -o ORG kstudy-main --url-auth public --idle-timeout 15s
fly sprites services register -o ORG kstudy-main http --port 8080 --cwd /home/sprite --env KSTUDY_SECRET=PASSWORD --env KSTUDY_STANDIN_URL=https://YOUR-STANDIN.sprites.app --env KSTUDY_URL=https://YOUR-MAIN.sprites.app --env KSTUDY_DATA=/home/sprite/kstudy_data -- python3 /home/sprite/kstudy.py serve
```

Last, add the timer and a monthly spend limit:

```
fly sprites automations create -o ORG kstudy-main heartbeat --cron "*/15 * * * *" --timezone Africa/Lagos --exec --after sleep_if_woken --timeout 10m -- env KSTUDY_DATA=/home/sprite/kstudy_data python3 /home/sprite/kstudy.py wake
fly sprites spend-limit set -o ORG kstudy-main 0.30
```

The URL is public so Telegram can reach it. Requests without the right secret header are refused, and visitors are sent to the web demo.

## Settings

| Variable | Default | What it does |
|---|---|---|
| `KSTUDY_AUTO` | `1` | `0` turns off self-testing |
| `KSTUDY_TESTS` | `10` | Self-tests per day |
| `KSTUDY_VISITORS` | `15` | Live tests a day for all Telegram visitors together |
| `KSTUDY_UTC_OFFSET` | `1` | Your time zone, in hours from UTC |
| `KSTUDY_MODEL` | `openrouter/free` | Any OpenRouter model |
| `KSTUDY_SITE` | the live demo | Where visitors are sent |

## Test

```
python3 test_kstudy.py
python3 test_autonomy.py
```

Both run against fake Box, Telegram and AI services. No accounts or packages needed.

## Files

- `kstudy.py`: the bot, the stand-in and the demo server (Python standard library only)
- `demo.html`: the web demo
- `test_kstudy.py`: drills, drafts, permissions and the web demo
- `test_autonomy.py`: self-testing, plain-English plans, scheduling, visitors and the webhook

Built with Claude.
