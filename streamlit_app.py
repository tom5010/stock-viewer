"""啟動程式：用存取碼下載私人程式庫裡的程式，再執行。這裡沒有任何資料，沒有存取碼就什麼都打不開。

要在主機的 Secrets 設定兩項：STOCKTOOL_REPO（帳號/程式庫）和 STOCKTOOL_TOKEN（只能讀那一個程式庫的存取碼）。
"""
import io
import os
import shutil
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

import streamlit as st

HERE = Path(__file__).resolve().parent
TAKE = ("app.py", "stocktool", "pages_ui", "assets", "測試登記", "高手課程", "名單規則.toml")


@st.cache_resource(show_spinner=False)
def fetch():
    """主機每次重新啟動才下載一次。先全部解開再換上去。"""
    q = urllib.request.Request(f"https://api.github.com/repos/{os.environ['STOCKTOOL_REPO']}/tarball/main", headers={"User-Agent": "StockTool"})
    q.add_unredirected_header("Authorization", "Bearer " + os.environ["STOCKTOOL_TOKEN"])      # 轉址時不帶過去
    with urllib.request.urlopen(q, timeout=60) as r:
        data = r.read()
    with tempfile.TemporaryDirectory(dir=HERE) as t:
        with tarfile.open(fileobj=io.BytesIO(data)) as z:
            z.extractall(t, filter="data")
        root = next(p for p in Path(t).iterdir() if p.is_dir())
        for n in TAKE:
            old = HERE / n
            if old.is_dir():
                shutil.rmtree(old)
            os.replace(root / n, old)
    return True


try:
    for k in ("STOCKTOOL_REPO", "STOCKTOOL_TOKEN"):
        os.environ[k] = str(st.secrets[k]).strip()
except (KeyError, FileNotFoundError):
    st.info("還沒有設定存取碼，這裡沒有東西可以看。")
    st.stop()
os.environ["STOCKTOOL_CLOUD"] = "page"
try:
    fetch()
except OSError as e:
    st.error(f"拿不到程式。存取碼可能過期或貼錯了。（{type(e).__name__} {getattr(e, 'code', '')}）")
    st.stop()
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
os.chdir(HERE)
exec(compile((HERE / "app.py").read_text("utf-8"), str(HERE / "app.py"), "exec"), {"__name__": "__main__", "__file__": str(HERE / "app.py")})
