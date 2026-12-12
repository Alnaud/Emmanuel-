"""Run this ONCE on your laptop to connect Emmanuel to your Google account.

    pip install google-auth-oauthlib
    python get_google_token.py client_secret.json

A browser opens. Sign in with the Google account that owns your YouTube channel
and allow access. The script then prints your refresh token: paste it into
GitHub as the GOOGLE_REFRESH_TOKEN secret. Never share it or put it in the code.
"""

import sys

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/drive",
]

if len(sys.argv) != 2:
    sys.exit("Usage: python get_google_token.py client_secret.json")

flow = InstalledAppFlow.from_client_secrets_file(sys.argv[1], SCOPES)
creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
print("\nGOOGLE_REFRESH_TOKEN (keep it secret):\n")
print(creds.refresh_token)
print("\nGOOGLE_CLIENT_ID:", creds.client_id)
print("(GOOGLE_CLIENT_SECRET is in your client_secret.json file.)")
