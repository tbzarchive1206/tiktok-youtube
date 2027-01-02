"""Build data.js from the public Google Sheet every six hours."""
from __future__ import annotations
import io,json,re,urllib.request
from datetime import datetime,timedelta,timezone
from pathlib import Path
from openpyxl import load_workbook

SHEET_ID="1C0DP7DKN5QCO5GXdNDWYmvuK8RtGEkYp"
URL=f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=xlsx"
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"data.js"
ALIASES={
 "date":{"data","data (yymmdd)","data (yymmdd","data yymmdd","date","upload date","data dodania"},
 "categories":{"kategoria","kategorie","category","categories"},
 "description":{"opis tiktoka","opis","description","caption"},
 "hashtags":{"hashtagi","hashtags","tags"},
 "members":{"czlonkowie the boyz","członkowie the boyz","czlonkowie","członkowie","members","member"},
 "account":{"konto","konto tiktok","konto TikTok","account","tiktok account","profil","profil tiktok"},
 "tiktok":{"link tiktok","link do tiktoka","tiktok url","tiktok link","tiktok"},
 "youtube":{"link youtube","link do youtube","youtube","youtube url","youtube link","link youtube shorts"},
 "drive":{"link google drive","google drive","google drive link","drive","drive link","link drive","link do google drive","link do pobrania","download link"}
}

def norm(v):return re.sub(r"\s+"," ",str(v or "").strip().lower().replace("_"," "))
def cell_value(c):return (str(c.hyperlink.target).strip() if c.hyperlink and c.hyperlink.target else str(c.value or "").strip())
def cols(headers):
 h=[norm(x) for x in headers];o={}
 for key,aliases in ALIASES.items():
  for i,v in enumerate(h):
   if v in aliases:o[key]=i;break
 return o

def tid(url):
 m=re.search(r"/video/(\d+)",url);return m.group(1) if m else ""
def youtubeid(url):
 m=re.search(r"(?:youtube(?:-nocookie)?\.com/(?:shorts/|embed/|v/)|youtube(?:-nocookie)?\.com/watch\?(?:[^#]*&)?v=|youtu\.be/)([A-Za-z0-9_-]{11})",url,re.I);return m.group(1) if m else ""
def instagram(url):
 return bool(re.search(r"(?:^|//)(?:www\.)?instagram\.com(?:/|$)",url,re.I))
def account(url):
 m=re.search(r"tiktok\.com/@([^/?#]+)",url,re.I);return m.group(1).lower() if m else ""
def instagram_account(url):
 m=re.search(r"instagram\.com/([A-Za-z0-9._]+)/?(?:\?|#|$)",url,re.I)
 if not m or m.group(1).lower() in {"p","reel","tv","stories","explore"}:return ""
 return m.group(1).lower()
def instagramdate(url):
 m=re.search(r"instagram\.com/(?:p|reel|tv)/([A-Za-z0-9_-]+)",url,re.I)
 if not m:return None
 alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";media_id=0
 for char in m.group(1):
  media_id=media_id*64+alphabet.index(char)
 millis=(media_id>>23)+1314220021721
 try:return datetime.fromtimestamp(millis/1000,timezone.utc)
 except (OverflowError,OSError,ValueError):return None
def parsedate(v,id_,post_url=""):
 if isinstance(v,datetime):d=v
 else:
  raw=str(int(v) if isinstance(v,(int,float)) and not isinstance(v,bool) and float(v).is_integer() else v or "").strip();d=None
  for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%d.%m.%Y", "%d/%m/%Y"):
   try:d=datetime.strptime(raw,fmt);break
   except ValueError:pass
  s=re.sub(r"\D","",raw)
  if len(s)==5:s="0"+s
  for fmt,l in (("%y%m%d",6),("%Y%m%d",8)):
   if d is None and len(s)==l:
    try:d=datetime.strptime(s,fmt);break
    except ValueError:pass
  if d is None and s.isdigit() and len(s)>=4:
   try:
    # Google Sheets may export an unformatted date as an Excel serial number.
    serial=int(s)
    if 20000<=serial<=80000:d=datetime(1899,12,30)+timedelta(days=serial)
   except (OverflowError,ValueError):pass
  if d is None and id_.isdigit():
   try:d=datetime.fromtimestamp(int(id_)>>32,timezone.utc)
   except Exception:pass
  if d is None:d=instagramdate(post_url)
 return (d.strftime("%Y-%m-%d"),d.year,d.strftime("%y%m%d")) if d else ("",0,"")
def memberlist(v):return [x.strip() for x in re.split(r"[,;/|\n]+",str(v or "")) if x.strip()]

def main():
 req=urllib.request.Request(URL,headers={"User-Agent":"tbzarchive-github-sync/3.0"})
 with urllib.request.urlopen(req,timeout=60) as r:data=r.read()
 if not data.startswith(b"PK"):raise RuntimeError("Google Sheet is not publicly downloadable as XLSX.")
 wb=load_workbook(io.BytesIO(data),data_only=True,read_only=False)
 items=[]
 for ws in wb.worksheets:
  rows=list(ws.iter_rows())
  header_i=None;cmap=None
  for i,row in enumerate(rows[:20]):
   c=cols([x.value for x in row])
   if "tiktok" in c:
    header_i=i;cmap=c;break
  if header_i is None:continue
  if "members" not in cmap:
   raise RuntimeError(f"Missing 'Członkowie THE BOYZ' column in {ws.title}. data.js was not changed.")
  for row in rows[header_i+1:]:
   def get(k):
    i=cmap.get(k);return cell_value(row[i]) if i is not None and i<len(row) else ""
   tt=get("tiktok");yt=get("youtube");id_=tid(tt) or youtubeid(yt);acc=get("account").strip().lstrip("@").lower() or account(tt)
   # The official account's Instagram post links are stored in the old TikTok column.
   # YouTube supplies the stable video ID for those rows.
   if not acc and instagram(tt):acc=instagram_account(tt) or ("officl_theboyz" if yt else "")
   if not id_ or not acc:continue
   date_value=row[cmap["date"]].value if "date" in cmap else row[0].value
   date,year,code=parsedate(date_value,"" if acc=="officl_theboyz" else tid(tt), "" if acc=="officl_theboyz" else tt)
   items.append({"tiktokId":id_,"account":acc,"date":date,"dateCode":code,"year":year,"description":get("description"),"hashtags":get("hashtags"),"members":memberlist(get("members")),"categories":memberlist(get("categories")),"tiktokUrl":tt,"youtubeUrl":yt,"driveUrl":get("drive")})
 unique={(x["account"],x["tiktokUrl"] or x["tiktokId"]):x for x in items};items=list(unique.values());items.sort(key=lambda x:(x["date"],x["tiktokId"]),reverse=True)
 if not items:raise RuntimeError("No TikTok rows found. data.js was not changed.")
 payload={"sourceSpreadsheet":f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit","videos":items}
 text=json.dumps(payload,ensure_ascii=False,separators=(",",":"),).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
 OUT.write_text("window.TIKTOK_ARCHIVE_DATA="+text+";\n",encoding="utf-8")
 print(f"Wrote {len(items)} videos; YouTube links: {sum(bool(x['youtubeUrl']) for x in items)}")
if __name__=="__main__":main()
