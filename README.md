# tom-agent

Runs on GitHub Actions once an hour, with this PC switched off.

- **News reel** when the same story is at 3 or more outlets, at least one mainstream, in the last 18 hours.
- **Tip reel** ("you are doing X wrong") if a day has had no news reel by 18:00 US Eastern.
- At most 3 reels a day.
- Before anything is made: every quote must be on the source page, every figure must be in a quote, and a second Gemini pass checks the script.
- Gemini is used through its website, signed out, with Playwright: no API key. If Google changes the page or blocks the runner, no reel is made and the run fails.
- Nothing is posted until the repository variable `POSTING` is `on`. Until then each video is saved on the run page (Actions > run > `reel`) for 7 days.

## Sign-ins you add once (Settings > Secrets and variables > Actions)

| Secret | Where it comes from |
|---|---|
| `YT_CLIENT_ID`, `YT_CLIENT_SECRET` | Google Cloud console: new project, enable "YouTube Data API v3", create an OAuth client of type Desktop app. Publish the consent screen, or the token expires after 7 days |
| `YT_REFRESH_TOKEN` | Sign in once with that client as the channel owner, scope `youtube.upload` |
| `IG_USER_ID`, `IG_TOKEN` | developers.facebook.com: app with Instagram content publishing, on the professional account linked to the Facebook Page; use a long-lived token |

**YouTube keeps uploads from a new, unaudited API project private.** Request the API compliance audit early. Until it passes, upload the saved video by hand.
An Instagram token lasts about 60 days and has to be renewed.

Turn on the "AI-generated" label in Instagram if the post does not show it: the upload API call here does not set it. YouTube uploads are marked as altered or synthetic.

## Brand deals

Sponsored reels are not made by this job. When one is booked: disclose it in the video and with the platform's paid-partnership label, never present it as news,
claims come from the brand's own facts, and Tom never says they used or liked the product.

## Limits of the free setup

- Tom is a loop of pre-rendered clips (`make_tom_clips.py`, on the PC); they do not lip-sync new lines.
- GitHub starts scheduled jobs late or drops them, so the job asks to run four times an hour. A private repository has a monthly allowance of free minutes.
- A scheduled workflow in a repository with no activity for 60 days gets switched off; the state commit keeps it active while reels are being made.
