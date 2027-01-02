import importlib.util
import pathlib

P = pathlib.Path(__file__).resolve().parents[1] / "skills/marketing-measurement-engineer-agent/scripts/utm_matrix.py"
spec = importlib.util.spec_from_file_location("utm_matrix", P)
um = importlib.util.module_from_spec(spec)
spec.loader.exec_module(um)

HEAD = "base_url,source,medium,campaign,content,term\n"


def test_build_good_link():
    links, probs = um.build(HEAD + "https://example.com/a?x=1,newsletter,email,spring,top,\n")
    assert probs == []
    assert links == ["https://example.com/a?x=1&utm_source=newsletter&utm_medium=email&utm_campaign=spring&utm_content=top"]


def test_lint_catches_case_vocab_and_missing():
    _, probs = um.build(HEAD + "https://example.com/a,News Letter,mail,,,\n")
    text = " ".join(probs)
    assert "campaign is empty" in text and "lowercase" in text and "agreed list" in text


def test_lint_catches_personal_data_and_existing_tags():
    email = "jo" + chr(64) + "example.org"
    _, probs = um.build(HEAD + f"https://example.com/a?utm_source=x,{email},email,spring,,\n")
    text = " ".join(probs)
    assert "personal data" in text and "already carries" in text


def test_plan_needs_key_event_and_no_tap_lead():
    bad = "event,trigger,key_event,counts_as_lead\nchat_click,tap on chat,no,yes\n"
    probs = um.plan(bad)
    assert len(probs) == 2
    good = "event,trigger,key_event,counts_as_lead\ngenerate_lead,thank-you page,yes,yes\nchat_click,tap,no,no\n"
    assert um.plan(good) == []


# --- hard inputs that used to lose a parameter or pass with a problem --------------------------------------
PLAN = "event,trigger,key_event,counts_as_lead\n"


def cli(cmd, data, *args):
    import contextlib, io, tempfile
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        p = pathlib.Path(d) / "x.csv"
        if data is not None:
            p.write_bytes(data if isinstance(data, bytes) else data.encode())
        code = um.main([cmd, str(p), "--profile", str(p.parent / "none.md"), *args])
    return code, out.getvalue()


def test_a_date_is_not_a_phone_number():
    links, probs = um.build(HEAD + "https://example.com/a,news,email,launch-2026-01-15,,\n")
    assert probs == [] and "utm_campaign=launch-2026-01-15" in links[0]
    phone = "+1 415-" + "555-0100"
    assert any("personal data" in p for p in um.build(HEAD + f"https://example.com/a,news,email,launch,,{phone}\n")[1])


def test_every_parameter_of_the_page_is_kept():
    for base in ("https://example.com/p?ref&id=5&a=", "https://example.com/p?q=a%20b", "https://example.com/p?x=1&"):
        links, probs = um.build(HEAD + base + ",news,email,spring,,\n")
        assert probs == [] and links[0].startswith(base.strip("&") + "&utm_source=news"), links
    assert um.build(HEAD + "https://example.com/p#top,news,email,spring,,\n")[0][0].endswith("utm_campaign=spring#top")


def test_personal_data_in_the_page_link_is_found():
    at = chr(64)
    for base in (f"https://example.com/?email=a{at}b.com", "https://example.com/?u=a%40b.com", f"https://example.com/u/a{at}b.com", "https://example.com/?phone=555"):
        links, probs = um.build(HEAD + base + ",news,email,spring,,\n")
        assert links == [] and "personal data" in probs[0], (base, probs)
    assert um.build(HEAD + "https://example.com/p?id=12345" + "67890,news,email,spring,,\n")[1] == []


def test_opened_an_account_is_not_a_tap():
    assert um.plan(PLAN + "account_opened,server confirms,yes,yes\n") == []
    for event in ("form_open", "form_opened", "chatClick", "outbound_click", "onclick", "tap_call", "page_scroll", "view_item"):
        assert any("looks like a tap" in p for p in um.plan(PLAN + f"{event},,yes,yes\n")), event


def test_an_unknown_yes_or_no_is_reported_and_any_case_is_read():
    assert um.plan(PLAN + "lead,thank-you page,YES,x\n") == []
    probs = um.plan(PLAN + "lead,thank-you page,yes,yes\nchat,tap,no,maybe\n")
    assert probs == ["'chat': counts_as_lead is 'maybe', write yes or no"], probs


def test_the_same_row_twice_is_one_link():
    row = "https://example.com/a,news,email,spring,,\n"
    links, probs = um.build(HEAD + row + row)
    assert len(links) == 1 and probs == ["line 3: the same link as line 2, printed once"]


def test_files_with_no_rows_or_columns_are_errors_and_excel_files_are_read():
    row = "https://example.com/a,news,email,spring,,\n"
    for cmd, data in (("build", HEAD), ("plan", PLAN), ("build", ""), ("plan", "name\nx\n"), ("build", None)):
        code, out = cli(cmd, data)
        assert code == 2 and "error: " in out, (cmd, out)
    for enc in ("utf-8-sig", "utf-16"):
        assert cli("build", (HEAD + row).encode(enc))[0] == 0
    assert cli("build", HEAD.upper() + row, "--media", "Email, cpc")[0] == 0


def test_a_long_cell_is_not_slow():
    import time
    start = time.perf_counter()
    for text in ("a" * 120_000, "a@" * 60_000, "https://a.com/" + "a" * 120_000):
        um.build(HEAD + f"https://example.com/a,x,email,{text},,\n{text},x,email,y,,\n")
    assert time.perf_counter() - start < 10, time.perf_counter() - start
    assert um.personal("a" * 90 + chr(64) + "mail.example")


def test_a_link_with_a_comma_stays_in_one_cell():
    import contextlib
    import csv
    import io
    import tempfile
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(out):
        p = pathlib.Path(d, "m.csv")
        p.write_text(HEAD + '"https://a.com/?ids=1,2",x,email,y,,\nhttps://a.com/b,x,email,y,,\n')
        assert um.main(["build", str(p), "--profile", d + "/none.md"]) == 0
    rows = list(csv.reader(io.StringIO(out.getvalue())))
    assert [len(r) for r in rows] == [1, 1, 1] and rows[1][0].startswith("https://a.com/?ids=1,2&") and rows[2] == ["https://a.com/b?utm_source=x&utm_medium=email&utm_campaign=y"], rows


def test_a_page_link_with_a_space_or_no_site_is_not_printed():
    for base in ("https://example.com/spring offer", "https:///offer"):
        links, probs = um.build(HEAD + base + ",news,email,spring,,\n")
        assert links == [] and "base_url" in probs[0], (base, links, probs)
    assert um.build(HEAD + "https://example.com/spring%20offer,news,email,spring,,\n")[1] == []


def test_a_plan_where_nothing_counts_as_a_lead_fails():
    probs = um.plan(PLAN + "newsletter_signup,server confirms,yes,no\nchat_click,tap,no,no\n")
    assert len(probs) == 1 and "no event counts as a lead" in probs[0], probs
