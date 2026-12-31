# Changelog

All notable changes to Marketing Measurement Engineer Agent are listed here. Versions follow semantic versioning.

## v0.5.0

- New: `assets/where-from.js` for your site. It writes the source of a visit into every form and into the ready text of WhatsApp and mail links. It sends nothing, sets no cookie and stores nothing before `whereFrom.allow()` is called.
- New: `assets/test-page.html` shows 8 checks of the script in your browser. Tests run in node.
- New: `references/asset-code-chain.md` covers form services, forms sent by code, several pages before the form and the GA4 parameter, with links and dates.
- Changed: `SKILL.md` is three steps for one person. The set-up asks 3 questions.

## v0.4.1

- Fixed: a page link lost its parameters with no value (`?ref&id=5&a=` became `?id=5`). Every parameter is kept as you wrote it.
- Fixed: an email address or a phone parameter in the page link was passed and would have gone to your analytics tool. No link is made now and the row is named.
- Fixed: a campaign with a date (launch-2026-01-15) was refused as personal data.
- Fixed: `account_opened` was called a tap. A form that is opened still is one.
- Fixed: "maybe" in a yes or no column counted as no without a word. It is reported now, and yes, YES and x are read as yes.
- Fixed: the same row twice gave the same link twice with no note.
- Fixed: a file with no rows gave exit 0, and a missing file or column crashed the script or gave a list of wrong problems. Each is one error line and exit 2. A file saved by Excel as "CSV UTF-8" is read.
- `SKILL.md` and the README now say what the script does not see.

## v0.4.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `marketing-measurement-engineer-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
