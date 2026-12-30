"""Official APIs only. YouTube Data API (resumable upload) and Instagram Graph API (resumable Reels upload)."""
import os, time
import requests


def youtube(video, title, description):
    tok = requests.post("https://oauth2.googleapis.com/token", timeout=60, data={"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).json()["access_token"]
    meta = {"snippet": {"title": title[:100], "description": description[:4900], "categoryId": "28"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", json=meta, timeout=60,
                      headers={"Authorization": f"Bearer {tok}", "X-Upload-Content-Type": "video/mp4"})
    r.raise_for_status()
    r = requests.put(r.headers["Location"], data=video.read_bytes(), headers={"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"}, timeout=600)
    r.raise_for_status()
    return f"https://youtube.com/shorts/{r.json()['id']}", r.json()["status"]["privacyStatus"]


def instagram(video, caption):
    api, user, tok = "https://graph.facebook.com/v23.0", os.environ["IG_USER_ID"], os.environ["IG_TOKEN"]
    c = requests.post(f"{api}/{user}/media", data={"media_type": "REELS", "upload_type": "resumable", "caption": caption[:2200], "access_token": tok}, timeout=60)
    c.raise_for_status(); cid = c.json()["id"]
    u = requests.post(f"https://rupload.facebook.com/ig-api-upload/v23.0/{cid}", data=video.read_bytes(), timeout=600,
                      headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(video.stat().st_size)})
    u.raise_for_status()
    for _ in range(60):
        st = requests.get(f"{api}/{cid}", params={"fields": "status_code", "access_token": tok}, timeout=60).json().get("status_code")
        if st == "FINISHED":
            break
        if st == "ERROR":
            raise RuntimeError("Instagram could not process the video")
        time.sleep(10)
    r = requests.post(f"{api}/{user}/media_publish", data={"creation_id": cid, "access_token": tok}, timeout=60); r.raise_for_status()
    return r.json()["id"]
