# Changelog

All notable changes to Marketing Measurement Engineer Agent are listed here. Versions follow semantic versioning.

## v0.5.6

- Fixed: a saved answer from `.crew/` won over an option that you typed in its short form. Typing the start of an option now counts the same as typing it in full.

## v0.5.5

- `where-from.js` keeps the code of the post or ad when the visitor comes back from a payment or sign-in page. Before, the name of that page replaced it.
- `utm_matrix.py build` names a page link that holds a space or has no site in it. Before, it printed a link that breaks when it is posted.
- `utm_matrix.py plan` fails when no event counts as a lead, as the skill says. Before, it said "plan ok".

## v0.5.4

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.3

- The page has a new title: "Marketing Measurement Engineer: know which marketing brings your customers". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.2

- Fixed: the crew's hub refused v0.5.1, because two pages showed a live script tag. They name its attributes now. The whole line stands at the top of `where-from.js`, ready to copy. The file has not changed.

## v0.5.1

**Replace `where-from.js` on your site if you copied v0.5.0.**

- Fixed: for a visitor who came through a tagged link, a mail link to `name+tag@` went to another address and a `wa.me/+49...` link lost its number. Only the text is changed now, never the address or the number.
- Fixed: after `whereFrom.forget()` the forms on the open page still held the click id. The fields are emptied at once. The Ref line in a chat link stays until the next page.
- Changed: `wf_landing` is only the first folder of the page. The whole path could hold a mail address or a secret code, although the file said such things were dropped.
- Fixed: a crafted link could put a spreadsheet formula or invisible characters into your form. Both are taken out.
- Fixed: a click id of digits only is dropped, because it could be a phone number.
- Fixed: without tags the Ref line could end in the address of a foreign site, which a chat turns into a link. Its dots are hyphens now.
- Fixed: `utm_matrix.py` took half a minute for one very long cell, and a link with a comma fell into two columns.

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
