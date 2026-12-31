"""where-from.js: its reading and link parts run in node. Without node the test says that it did not run."""
import json
import pathlib
import shutil
import subprocess

JS = pathlib.Path(__file__).resolve().parent.parent / "skills" / "marketing-measurement-engineer-agent" / "assets" / "where-from.js"
NODE = shutil.which("node")


def node(calls):
    """calls: [[function, arg, arg], ...] -> list of answers"""
    code = "const w=require(process.argv[1]);const c=JSON.parse(process.argv[2]);console.log(JSON.stringify(c.map(([f,...a])=>w[f](...a))))"
    r = subprocess.run([NODE, "-e", code, str(JS), json.dumps(calls)], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def skipped():
    if not NODE:
        print("NOT RUN: where-from.js was not tested, there is no node here")
    return not NODE


def test_reads_tags_click_id_and_site():
    if skipped():
        return
    a, b, c, d = node([["read", "https://shop.example/cakes?utm_source=Instagram&utm_medium=social&utm_campaign=2026-12-24_sale&utm_content=reel-3&gclid=Abc_123-x", "https://www.instagram.com/"],
                       ["read", "https://shop.example/", "https://shop.example/about"], ["read", "https://shop.example/", "https://news.example/a?b=c"], ["read", "nonsense", ""]])
    assert a == {"source": "Instagram", "medium": "social", "campaign": "2026-12-24_sale", "content": "reel-3", "code": "reel-3", "click_type": "gclid", "click_id": "Abc_123-x",
                 "from_site": "instagram.com", "landing": "/cakes"}
    assert b is None and c["from_site"] == "news.example" and d is None


def test_personal_data_and_markup_are_dropped():
    if skipped():
        return
    at = chr(64)
    base = "https://shop.example/?utm_source="
    out = node([["read", base + f"ann{at}mail.example&utm_medium=x", ""], ["read", base + "x&utm_campaign=%2B44%2020%207946%200958", ""], ["read", base + "x&utm_content=%3Cscript%3E%22", ""],
                ["read", base + "x&ac=a%20b%22onload", ""], ["read", base + "x&gclid=%3Cb%3Exxxxxx", ""], ["clean", "1,234.50", 80]])
    assert out[0]["source"] == "" and out[1]["campaign"] == "" and out[2]["content"] == "script" and out[3]["code"] == "" and out[4]["click_id"] == "" and out[5] == "1,234.50"


def test_only_chat_and_mail_links_change_and_only_once():
    if skipped():
        return
    one = node([["tag", "https://wa.me/15550100?text=Hello%20%26%20hi", "reel-3"]])[0]
    assert one == "https://wa.me/15550100?text=Hello%20%26%20hi%0A%0ARef%3A%20reel-3"
    two, same, other, none, fake, mail = node([["tag", one, "ad-9"], ["tag", one, "reel-3"], ["tag", "https://shop.example/?text=a", "x"], ["tag", "https://wa.me/1", ""],
                                              ["tag", "https://wa.me.evil.example/1", "x"], ["tag", "mailto:?subject=A%20B", "x1"]])
    assert two.endswith("Ref%3A%20ad-9") and "reel-3" not in two and same == one
    assert other == "https://shop.example/?text=a" and none == "https://wa.me/1" and fake == "https://wa.me.evil.example/1"
    assert "subject=A%20B" in mail and mail.endswith("body=Ref%3A%20x1")


def test_the_script_sends_nothing():
    code = JS.read_text(encoding="utf-8")
    for word in ("fetch(", "XMLHttpRequest", "sendBeacon", "document.cookie", "localStorage", "new Image", "eval(", "innerHTML"):
        assert word not in code, word
