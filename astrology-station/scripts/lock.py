"""Lock a built chart page behind a password, for publishing on the open web (mushin.space).

The page is encrypted (AES-256-GCM, key from the password with PBKDF2-SHA256, 600,000 rounds) and wrapped in a
small unlock screen. Without the password the published file holds no readable chart, name or birth data.
The browser decrypts it with the Web Crypto API and then shows the page.

  python lock.py charts/marco/page.html --codename <codename> --password "<password>" --out charts/marco/index.html
  python lock.py --unlock https://mushin.space/charts/<codename>/ --password "<password>" --out page.html   (recover a published page)
"""
import argparse, base64, json, os, re, sys, urllib.request
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ROUNDS = 600_000


def key_for(password, salt):
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ROUNDS).derive(password.encode("utf-8"))


def full_document(page):
    """Built pages are body fragments (for artifact hosting); give them a full document for the open web."""
    if page.lstrip().lower().startswith("<!doctype"):
        return page
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow">'
            '</head><body>' + page + '</body></html>')


WRAPPER = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>Natal Crystal · __CODE__</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600&family=Inter:wght@400;500&family=JetBrains+Mono:wght@400&display=swap">
<style>
:root { color-scheme: dark; }
* { box-sizing: border-box; }
html, body { height: 100%; margin: 0; }
body { background: radial-gradient(ellipse at 50% 35%, #141737 0%, #070814 70%); color: #e6e7f5; font-family: Inter, system-ui, sans-serif; display: grid; place-items: center; padding: 16px; }
.card { width: min(380px, 100%); text-align: center; }
.code { font-family: "JetBrains Mono", ui-monospace, monospace; font-size: 0.72rem; letter-spacing: 0.18em; text-transform: uppercase; color: #9195b8; }
h1 { font-family: "Space Grotesk", system-ui, sans-serif; font-weight: 600; font-size: 1.9rem; margin: 6px 0 22px; }
form { display: flex; flex-direction: column; gap: 10px; }
input { font: inherit; padding: 12px 14px; border-radius: 10px; border: 1px solid #332e66; background: #0e1124; color: #e6e7f5; text-align: center; }
input:focus-visible, button:focus-visible { outline: 2px solid #8fa2ff; outline-offset: 2px; }
button { font: inherit; font-weight: 500; padding: 12px; border-radius: 10px; border: 1px solid #6f4dff; background: #6f4dff; color: #fff; cursor: pointer; }
button[disabled] { opacity: 0.6; cursor: progress; }
.msg { min-height: 1.4em; font-size: 0.85rem; color: #ff9a9a; }
.star { width: 6px; height: 6px; border-radius: 50%; background: #ffd36b; box-shadow: 0 0 14px 4px rgba(255, 211, 107, 0.55); margin: 0 auto 18px; }
</style></head>
<body><main class="card">
<div class="star" aria-hidden="true"></div>
<div class="code">__CODE__</div>
<h1>Natal Crystal</h1>
<form id="f"><label for="p" class="code" style="letter-spacing:.08em">Password</label>
<input id="p" type="password" autocomplete="current-password" required autofocus>
<button id="b" type="submit">Open the chart</button><div class="msg" id="m" role="status"></div></form>
</main>
<script>
const SEALED = __SEALED__;
const b64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
document.getElementById("f").addEventListener("submit", async e => {
  e.preventDefault();
  const btn = document.getElementById("b"), msg = document.getElementById("m");
  btn.disabled = true; msg.textContent = "";
  try {
    const base = await crypto.subtle.importKey("raw", new TextEncoder().encode(document.getElementById("p").value), "PBKDF2", false, ["deriveKey"]);
    const key = await crypto.subtle.deriveKey({ name: "PBKDF2", salt: b64(SEALED.salt), iterations: SEALED.rounds, hash: "SHA-256" }, base, { name: "AES-GCM", length: 256 }, false, ["decrypt"]);
    const plain = await crypto.subtle.decrypt({ name: "AES-GCM", iv: b64(SEALED.iv) }, key, b64(SEALED.data));
    const html = new TextDecoder().decode(plain);
    document.open(); document.write(html); document.close();
  } catch (err) {
    msg.textContent = "That password didn't open it."; btn.disabled = false;
  }
});
</script></body></html>
"""


def lock(page, password, code):
    salt, iv = os.urandom(16), os.urandom(12)
    data = AESGCM(key_for(password, salt)).encrypt(iv, full_document(page).encode("utf-8"), None)
    sealed = dict(v=1, rounds=ROUNDS, salt=base64.b64encode(salt).decode(), iv=base64.b64encode(iv).decode(), data=base64.b64encode(data).decode())
    return WRAPPER.replace("__CODE__", code).replace("__SEALED__", json.dumps(sealed))


def unlock(wrapper, password):
    m = re.search(r"const SEALED = (\{.*?\});", wrapper, re.S)
    if not m:
        sys.exit("No sealed page found in that file.")
    S = json.loads(m.group(1)); b = base64.b64decode
    return AESGCM(key_for(password, b(S["salt"]))).decrypt(b(S["iv"]), b(S["data"]), None).decode("utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("page", nargs="?"); ap.add_argument("--codename"); ap.add_argument("--password", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--unlock", help="a published chart URL or local index.html to decrypt")
    A = ap.parse_args()
    if A.unlock:
        src = urllib.request.urlopen(A.unlock).read().decode() if A.unlock.startswith("http") else open(A.unlock).read()
        open(A.out, "w").write(unlock(src, A.password)); print("Unlocked to", A.out)
    else:
        if not (A.page and A.codename):
            sys.exit("Give the page path and --codename.")
        code = A.codename.strip().lower()
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,40}", code):
            sys.exit("Codename: lowercase letters, digits and hyphens only.")
        out = lock(open(A.page).read(), A.password, code)
        assert unlock(out, A.password).endswith("</html>")  # round-trip check before anything is published
        open(A.out, "w").write(out); print(f"Locked {A.page} -> {A.out} ({len(out) // 1024} KB), codename {code}")
