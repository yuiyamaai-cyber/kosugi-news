"""こすぎニュース: Googleニュース RSS を取得し、ページ用の feed.json を作る。
使い方: python3 build_feed.py [出力パス] [前回のfeed.json（あれば前回分も残す）]  → feed.json を ArtifactData で feed/current に set する。"""
import sys, re, json, email.utils, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

QUERIES = ["武蔵小杉", "中原区", "小杉 再開発", "新丸子 OR 元住吉 OR 向河原"]
DROP_SRC = {"中古車のガリバー","DMMぱちタウン","健美家","ホットペッパーグルメ","メディカルドック","TVer",
            "分譲マンションカタログ","cowcamo.jp","CHINTAI","紀伊國屋書店ウェブストア"}
TRUSTED = {"タウンニュース","選挙ドットコム","川崎市","武蔵小杉ブログ（武蔵小杉ライフ 公式ブログ）"}
LOCAL = re.compile("武蔵小杉|小杉|中原|新丸子|元住吉|向河原|新城|等々力|井田|平間|丸子|住吉|今井|下沼部|木月|フロンターレ|富士通|オズ通り|ブレーメン|法政通り|川崎")
AREAS = [("武蔵小杉","武蔵小杉|小杉|コスギ|グランツリー"),("新丸子","新丸子|丸子"),("元住吉","元住吉|住吉|オズ通り|ブレーメン|法政通り"),
         ("向河原","向河原|下沼部"),("武蔵新城","新城"),("等々力","等々力|とどろき|フロンターレ")]
CATS = [("行政・安全","遅れ|遅延|運休|見合わせ|市議|選挙|知事|陥没|下水|火災|火事|消防|防災|市長|要望|終活|特別市|プロポーザル|交通安全|事故|駐輪場|マスタープラン|モビステ|救急"),
        ("開店・閉店","オープン|OPEN|出店|開業|誕生|跡地|新ショップ|復活|閉店"),
        ("イベント","開催|フェスタ|まつり|祭|マルシェ|コンサート|講座|教室|ワークショップ|展示|びっくり市|ハロウィン|ハロウィーン|クリスマス|楽市|イルミ|募集|大会|キャンドル|御会式"),
        ("スポーツ","フロンターレ|富士通|サッカー|野球|バスケ|ブレイブ|陸上|ドラフト|レッドウェーブ"),
        ("グルメ","グルメ|カフェ|ランチ|ケバブ|焼鳥|居酒屋|オムライス|推しメシ|牡蠣|ラーメン|ビュッフェ|コーヒー|食べ"),
        ("まち・暮らし","")]

def fetch(q):
    url = "https://news.google.com/rss/search?q=" + urllib.parse.quote(q) + "+when:30d&hl=ja&gl=JP&ceid=JP:ja"
    with urllib.request.urlopen(url, timeout=20) as r:
        return ET.fromstring(r.read())

seen, out = set(), []
for q in QUERIES:
    for it in fetch(q).iter("item"):
        t = it.findtext("title") or ""; src_el = it.find("source"); src = src_el.text if src_el is not None else ""
        if t.endswith(" - " + src): t = t[:-len(src) - 3]
        t = re.sub(r"^[＜<]?画像\d+ ?/ ?\d+[＞>]", "", t).strip()
        t = re.sub(r"｜武蔵小杉駅周辺｜武蔵小杉ブログ.*$", "", t)
        if src in DROP_SRC or t in seen or "℃" in t: continue
        if src.startswith("東急") and not re.search("武蔵小杉|元住吉|新丸子|中原", t): continue
        if not LOCAL.search(t) and src not in TRUSTED: continue
        seen.add(t)
        out.append(dict(title=t, source=src, url=it.findtext("link"),
                        published=email.utils.parsedate_to_datetime(it.findtext("pubDate")).isoformat(),
                        category=next(c for c, p in CATS if p == "" or re.search(p, t)),
                        areas=[a for a, p in AREAS if re.search(p, t)] or ["中原区"],
                        kind="official" if src == "川崎市" else "media"))

out.sort(key=lambda x: x["published"], reverse=True)
now = datetime.now(timezone(timedelta(hours=9))).isoformat(timespec="minutes")
path = sys.argv[1] if len(sys.argv) > 1 else "feed.json"
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from geo_assign import assign
for n in out: assign(n)
if len(sys.argv) > 2:
    cutoff = (datetime.now(timezone.utc) - timedelta(days=45)).isoformat()
    have = {n["title"] for n in out}
    for n in json.load(open(sys.argv[2])).get("items", []):
        if n["title"] not in have and n.get("published", "") >= cutoff[:10]:
            assign(n); out.append(n); have.add(n["title"])
    out.sort(key=lambda x: x["published"], reverse=True)
json.dump({"updatedAt": now, "items": out[:300]}, open(path, "w"), ensure_ascii=False)
print(f"{len(out)} items -> {path}")
