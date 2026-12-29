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
