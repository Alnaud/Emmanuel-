"""Emmanuel's YouTube poster.

Looks in one Google Drive folder ("Emmanuel uploads"). For every video there:
  1. reads an optional matching .json file (title, description, tags, made_for_kids)
  2. uploads the video to Arnold's YouTube channel
  3. moves the video and its .json/thumbnail to the Drive trash (Drive stays empty)

Runs from GitHub Actions on a schedule (see .github/workflows/youtube-upload.yml).
Secrets it needs (GitHub repo -> Settings -> Secrets and variables -> Actions):
  GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REFRESH_TOKEN, DRIVE_FOLDER_ID

Example for a video called zuba-ep5.mp4, put zuba-ep5.json next to it:
  {
    "title": "Zuba Stories: Kubara kugeza ku 10",
    "description": "Learn to count to 10 in Kinyarwanda and English!",
    "tags": ["kinyarwanda", "kids", "zuba stories"],
    "made_for_kids": true,
    "privacy": "private"
  }
"""

import io
import json
import os
import sys
import tempfile

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/drive",
]
VIDEO_EXT = (".mp4", ".mov", ".m4v", ".webm", ".avi", ".mkv")
THUMB_EXT = (".jpg", ".jpeg", ".png")
# One upload uses a big part of YouTube's free daily allowance, so keep this small.
MAX_PER_RUN = int(os.environ.get("MAX_UPLOADS_PER_RUN", "3"))
DEFAULT_KIDS = os.environ.get("DEFAULT_MADE_FOR_KIDS", "true").lower() == "true"
DRY_RUN = os.environ.get("DRY_RUN", "").lower() == "true"


def notify(title, msg):
    """Phone notification through the free ntfy app. Needs the NTFY_TOPIC GitHub secret."""
    topic = os.environ.get("NTFY_TOPIC")
    if not topic:
        return
    try:
        import urllib.request
        req = urllib.request.Request(f"https://ntfy.sh/{topic}", data=msg.encode("utf-8"),
                                     headers={"Title": title.encode("ascii", "ignore").decode(), "Tags": "movie_camera"})
        urllib.request.urlopen(req, timeout=10)
    except Exception as e:
        print(f"  (notification not sent: {e})")


def stem(name):
    return name.rsplit(".", 1)[0] if "." in name else name


def creds_from_env():
    missing = [k for k in ("GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "GOOGLE_REFRESH_TOKEN", "DRIVE_FOLDER_ID") if not os.environ.get(k)]
    if missing:
        sys.exit("Missing secrets: " + ", ".join(missing) + ". See youtube/README.md, step 4.")
    return Credentials(
        token=None,
        refresh_token=os.environ["GOOGLE_REFRESH_TOKEN"],
        client_id=os.environ["GOOGLE_CLIENT_ID"],
        client_secret=os.environ["GOOGLE_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=SCOPES,
    )


def list_folder(drive, folder_id):
    files, page = [], None
    while True:
        res = drive.files().list(
            q=f"'{folder_id}' in parents and trashed = false",
            fields="nextPageToken, files(id, name, mimeType, createdTime)",
            orderBy="createdTime",
            pageToken=page,
        ).execute()
        files += res.get("files", [])
        page = res.get("nextPageToken")
        if not page:
            return files


def group(files):
    """Pair each video with its .json and thumbnail by file name."""
    by_stem = {}
    for f in files:
        by_stem.setdefault(stem(f["name"]).lower(), []).append(f)
    jobs = []
    for f in files:
        name = f["name"].lower()
        if not (name.endswith(VIDEO_EXT) or f.get("mimeType", "").startswith("video/")):
            continue
        sibs = by_stem.get(stem(f["name"]).lower(), [])
        meta = next((s for s in sibs if s["name"].lower().endswith(".json")), None)
        thumb = next((s for s in sibs if s["name"].lower().endswith(THUMB_EXT)), None)
        jobs.append({"video": f, "meta": meta, "thumb": thumb})
    return jobs


def download(drive, file_id, path):
    with io.FileIO(path, "wb") as fh:
        dl = MediaIoBaseDownload(fh, drive.files().get_media(fileId=file_id), chunksize=8 * 1024 * 1024)
        done = False
        while not done:
            _, done = dl.next_chunk()


def read_meta(drive, meta_file, video_name):
    meta = {}
    if meta_file:
        raw = drive.files().get_media(fileId=meta_file["id"]).execute()
        try:
            meta = json.loads(raw.decode("utf-8-sig"))
        except ValueError:
            print(f"  ! {meta_file['name']} is not valid JSON, using defaults")
    title = (meta.get("title") or stem(video_name).replace("-", " ").replace("_", " ")).strip()[:100]
    privacy = meta.get("privacy", "private")
    if privacy not in ("private", "unlisted", "public"):
        privacy = "private"
    return {
        "snippet": {
            "title": title,
            "description": str(meta.get("description", ""))[:5000],
            "tags": [str(t) for t in meta.get("tags", [])][:30],
            "categoryId": str(meta.get("category_id", "27")),  # 27 = Education
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": bool(meta.get("made_for_kids", DEFAULT_KIDS)),
        },
    }


def upload(youtube, path, body):
    req = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=MediaFileUpload(path, chunksize=8 * 1024 * 1024, resumable=True),
    )
    res = None
    while res is None:
        _, res = req.next_chunk()
    return res["id"]


def main():
    creds = creds_from_env()
    drive = build("drive", "v3", credentials=creds, cache_discovery=False)
    youtube = build("youtube", "v3", credentials=creds, cache_discovery=False)

    jobs = group(list_folder(drive, os.environ["DRIVE_FOLDER_ID"]))
    if not jobs:
        print("No new videos in the Drive folder. Nothing to do.")
        return
    print(f"Found {len(jobs)} video(s); uploading up to {MAX_PER_RUN} this run.")

    failures = 0
    for job in jobs[:MAX_PER_RUN]:
        v = job["video"]
        print(f"- {v['name']}")
        body = read_meta(drive, job["meta"], v["name"])
        print(f"  title: {body['snippet']['title']} | {body['status']['privacyStatus']} | kids: {body['status']['selfDeclaredMadeForKids']}")
        if DRY_RUN:
            continue
        try:
            with tempfile.TemporaryDirectory() as tmp:
                path = os.path.join(tmp, v["name"])
                download(drive, v["id"], path)
                video_id = upload(youtube, path, body)
                print(f"  uploaded: https://youtu.be/{video_id}")
                notify(f"New video posted: {body['snippet']['title'][:60]}",
                       f"https://youtu.be/{video_id} ({body['status']['privacyStatus']})."
                       + (" Make it public in YouTube Studio." if body['status']['privacyStatus'] == "private" else ""))
                if job["thumb"]:
                    tpath = os.path.join(tmp, job["thumb"]["name"])
                    download(drive, job["thumb"]["id"], tpath)
                    try:
                        youtube.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(tpath)).execute()
                        print("  thumbnail set")
                    except HttpError as e:
                        print(f"  ! thumbnail skipped (verify your channel with a phone number to allow custom thumbnails): {e.reason}")
        except HttpError as e:
            failures += 1
            print(f"  ! upload failed, file left in Drive to retry next run: {e}")
            if e.resp.status == 403 and "quota" in str(e).lower():
                print("  ! YouTube daily allowance used up; stopping until tomorrow.")
                break
            continue
        # Uploaded: move the files to Drive trash (recoverable for 30 days).
        for f in (v, job["meta"], job["thumb"]):
            if f:
                drive.files().update(fileId=f["id"], body={"trashed": True}).execute()
        print("  removed from Drive folder")

    if failures:
        sys.exit(1)


if __name__ == "__main__":
    main()
