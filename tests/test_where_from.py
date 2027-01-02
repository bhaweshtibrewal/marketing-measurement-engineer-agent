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


def test_the_number_and_the_address_keep_their_plus():
    if skipped():
        return
    at = chr(64)
    mail, chat, subject = node([["tag", f"mailto:sales+web{at}shop.example?subject=Hi", "ig-1"], ["tag", "https://wa.me/+15550100?text=Hi+you", "ig-1"], ["tag", "mailto:?subject=C++", "x1"]])
    assert mail == f"mailto:sales+web{at}shop.example?subject=Hi&body=Ref%3A%20ig-1", mail
    assert chat == "https://wa.me/+15550100?text=Hi%20you%0A%0ARef%3A%20ig-1", chat
    assert "subject=C%2B%2B" in subject, subject


def test_a_crafted_link_brings_no_formula_no_hidden_text_and_no_private_path():
    if skipped():
        return
    base = "https://a.example/?utm_source="
    got = node([["read", base + "%3DIMAGE(E2%26A2)&utm_medium=a%E2%80%AEb%E2%80%8Bc&utm_campaign=%20%2B%3D-@sum", ""], ["read", "https://a.example/invite/john.doe%40mail.example/tok123?utm_source=x", ""],
                ["read", "https://a.example/john.doe%40mail.example?utm_source=x", ""], ["read", "https://a.example/%E0%A4?utm_source=x", ""], ["read", "https://a.example/?fbclid=491701" + "234567", ""],
                ["read", "https://a.example/?fbclid=49-170-1" + "234567", ""]])
    assert got[0]["source"] == "IMAGE(E2&A2)" and got[0]["medium"] == "abc" and got[0]["campaign"] == "sum", got[0]
    assert got[1]["landing"] == "/invite" and got[2]["landing"] == "" and got[3]["landing"] == "" and got[4] is None and got[5] is None, got


def test_a_foreign_site_is_no_link_in_the_chat():
    if skipped():
        return
    d = node([["read", "https://a.example/", "https://evil-login.example/"]])[0]
    assert d["from_site"] == "evil-login.example" and node([["ref", d]]) == ["evil-login-example"]


def test_forget_empties_the_page_too():
    if skipped():
        return
    page = """
const fs=require('fs'),vm=require('vm');const fields=[];
const form={tagName:'FORM',hasAttribute:()=>false,getAttribute:()=>null,appendChild:e=>fields.push(e),querySelector:s=>fields.find(f=>s.includes('"'+f.name+'"'))||null};
const on={},kept={};const document={currentScript:{getAttribute:()=>'wait'},referrer:'',readyState:'complete',forms:[form],createElement:()=>({}),
 querySelectorAll:s=>s.startsWith('input')?fields:[],addEventListener:(n,f)=>on[n]=f};
const window={document,location:{href:'https://a.example/?gclid=ABCDEFGH123',hostname:'a.example'},sessionStorage:{setItem:(k,v)=>kept[k]=v,removeItem:k=>delete kept[k],getItem:k=>kept[k]||null}};
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),{window,URL,globalThis:window});
const id=()=>fields.find(f=>f.name==='wf_click_id').value;const out=[id()];window.whereFrom.allow();out.push(Object.keys(kept).length);window.whereFrom.forget();
on.submit({target:form});out.push(id(),window.whereFrom.data(),Object.keys(kept).length);console.log(JSON.stringify(out));"""
    r = subprocess.run([NODE, "-e", page, str(JS)], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout) == ["ABCDEFGH123", 1, "", None, 0], r.stdout


def test_a_way_back_from_a_payment_page_keeps_the_first_code():
    if skipped():
        return
    visit = """
const fs=require('fs'),vm=require('vm'),kept={};
function page(href,referrer){const window={location:{href,hostname:new URL(href).hostname},sessionStorage:{setItem:(k,v)=>kept[k]=v,removeItem:k=>delete kept[k],getItem:k=>kept[k]||null}};
 window.document={currentScript:{getAttribute:()=>'not-needed'},referrer,readyState:'complete',forms:[],createElement:()=>({}),querySelectorAll:()=>[],addEventListener:()=>{}};
 vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),{window,URL,globalThis:window});return window.whereFrom.ref();}
console.log(JSON.stringify([page('https://a.example/?utm_source=ig&utm_content=reel-3','https://instagram.example/'),page('https://a.example/book','https://a.example/'),
 page('https://a.example/thanks','https://pay.example/x'),page('https://a.example/?utm_content=ad-9','https://x.example/')]));"""
    r = subprocess.run([NODE, "-e", visit, str(JS)], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout) == ["reel-3", "reel-3", "reel-3", "ad-9"], r.stdout
