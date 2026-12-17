# Emmanuel posts your videos to YouTube

How it works:

1. A finished video goes into one Google Drive folder, **Emmanuel uploads**, with a small `.json` file next to it (title, description, tags).
2. Every evening at 20:17 Kigali time, GitHub runs `upload_from_drive.py` for free.
3. It uploads each new video to your YouTube channel and moves it from Drive to the trash, so Drive never fills up.

Nothing runs on your phone or laptop, and it costs nothing.

## Important limits

- **Uploads start as private.** Until Google audits your app, YouTube keeps every upload private. Open YouTube Studio, check the video, and make it public yourself. This also lets you catch mistakes before anyone sees them.
- **About 3 to 6 uploads a day.** Uploads use most of the free daily YouTube allowance. Extra videos wait in Drive for the next day.
- **Made for kids.** Uploads are marked "made for kids" by default, which is right for Zuba Stories. For other videos, put `"made_for_kids": false` in the `.json`.

## One-time setup (about 30 minutes, on your laptop)

### 1. Make a Google Cloud project
1. Go to https://console.cloud.google.com and sign in with the Google account that owns your YouTube channel.
2. Click the project picker at the top, choose **New project**, name it `Emmanuel`, and click **Create**.
3. Go to **APIs & Services → Library**. Search for and **Enable** both **YouTube Data API v3** and **Google Drive API**.

### 2. Set up the consent screen
1. Go to **APIs & Services → OAuth consent screen** (also called **Google Auth Platform**).
2. Choose **External**. App name: `Emmanuel`. Use your email for both support and contact.
3. Under **Audience**, add your own Gmail as a **test user**.
4. Under **Audience**, click **Publish app** to set it to **In production**.
   Do this step. If the app stays in "Testing", Google cancels the connection every 7 days and uploads stop. You don't need Google's verification: you are the only user.

### 3. Create the key and connect your account
1. Go to **APIs & Services → Credentials → Create credentials → OAuth client ID**. Choose **Desktop app** and click **Create**, then **Download JSON**. Rename the file `client_secret.json`.
2. On your laptop, open a terminal in this `youtube` folder and run:
   ```
   pip install google-auth-oauthlib
   python get_google_token.py client_secret.json
   ```
3. A browser opens. Sign in. You'll see "Google hasn't verified this app": click **Advanced → Go to Emmanuel (unsafe)**. It's your own app, so this is expected. Then allow both permissions.
4. The terminal prints your **refresh token**. Keep it secret.

### 4. Make the Drive folder and add the secrets
1. In Google Drive, create a folder called **Emmanuel uploads** and open it. The folder ID is the last part of the web address: `drive.google.com/drive/folders/THIS_PART`.
2. In GitHub, open the `Emmanuel-` repo, then **Settings → Secrets and variables → Actions → New repository secret**, and add four secrets:

| Name | Value |
| --- | --- |
| `GOOGLE_CLIENT_ID` | the client ID (printed by the script, also in client_secret.json) |
| `GOOGLE_CLIENT_SECRET` | `client_secret` from client_secret.json |
| `GOOGLE_REFRESH_TOKEN` | the token the script printed |
| `DRIVE_FOLDER_ID` | the folder ID from step 1 |

Your repo is public, but secrets stay hidden: nobody can read them, not even in the logs. Delete `client_secret.json` from your laptop afterwards, or at least never commit it.

### 5. Test it
1. Put a short test video in the Drive folder, for example `test.mp4`.
2. In GitHub, go to **Actions → Post videos to YouTube → Run workflow**. Tick **dry run** first: the log lists what it would upload.
3. Run it again without dry run. The log shows a `youtu.be/...` link, and the video appears in YouTube Studio as private.

## Adding a video

Put two files in **Emmanuel uploads** with the same name:

- `zuba-ep5.mp4`: the video
- `zuba-ep5.json`: the details

```json
{
  "title": "Zuba Stories: Kubara kugeza ku 10",
  "description": "Learn to count to 10 in Kinyarwanda and English!",
  "tags": ["kinyarwanda", "kids", "zuba stories"],
  "made_for_kids": true
}
```

You can also add `zuba-ep5.jpg` as a custom thumbnail. This needs your channel to be phone-verified in YouTube.

Without a `.json` file, the video is still uploaded, and its file name becomes the title.

## Phone notification when a video posts

Add one more GitHub secret: **Settings → Secrets and variables → Actions → New repository secret**, name `NTFY_TOPIC`, value = your secret ntfy topic (the same one the trader uses). Then each posted video sends a notification with its link to the ntfy app on your iPhone.
