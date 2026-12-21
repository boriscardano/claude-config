---
name: reader-documents
description: "Rules for anything a person outside the session will read. Load before you write, reformat, review or publish a note, report, letter, PDF, slide, web page or artifact, before you draft an email or Slack message for Boris, and before you brief agents to write a batch of documents."
---

# Documents and messages for readers

Mail, outreach, sharing and reporting conventions are in `~/.agent-config/private/work-conventions.md`. Publishing and sharing artifacts is in `~/.agent-config/private/artifacts.md`. Read the matching one first.

## Form

- **Prose and deliverables, chat included**: no em dashes (U+2014), numeric ranges may keep an en dash (2026-07-13). No semicolons. Written deliverables: no bold, except table headers, facts-table labels and the names the format notes in `~/.agent-config/private/work-conventions.md` allow (2026-07-16).
- **One document first, then the batch**: finish one, get Boris's comments, then fan out applying each comment to all. Brief writers from the project's single format document, not every rule in its AGENTS.md (2026-12-03). Show one example of a new presentation form (list, table, label) in chat and get his yes before a fleet rewrites many (2026-12-15).
- **One line, one basis**: figures side by side describe the same thing. Verifiers check this (2026-12-15). For investment figures, read this rule in full in `~/.agent-config/private/project-notes.md`.

## Checking

- **Figure checks are not readability checks**: one reviewer reads only the rendered pages, as Boris would, flagging every sentence needing explanation. Some documents also need two more readers: which ones, and what they check, is in the same private file (2026-12-03, 2026-11-30).
- **Every worker flag ends as a fix or a one-line question**: before calling a document ready, read every "Note for Boris", SHOULD and "left as is". Applying a colleague's edits from an older version, keep every correction made since, wording and figures, unless their edit deliberately changes it (2026-11-30).
- **Look at every page yourself before publishing or calling a document ready**: every PDF page, every web sheet at desktop and phone width with real web fonts, not a worker's claim. Judge usability (column widths, wrapped labels, squeezed tables, empty rows), not only overlaps. Web sheets grow with content (footer in normal flow), and the build checks overlap at several widths (2026-11-30, 2026-12-15).
- **A gap report** first says what is complete, then ranks gaps by whether they change figures or decisions, labels optional paperwork optional, and never relays a worker's raw inventory unweighed (2026-11-14).

## Reports and questions to Boris

- **Do not offer what a rule forbids or re-ask a settled decision**: check the repo's instructions and record new decisions there (2026-10-31).
- **Answer a colleague's complaint in their words**: make the asked-for behaviour happen and state the fix in one line, without turning internals into questions (2026-11-25).
- **Questions to Boris** start with the action you want in one plain sentence, then why, then why you ask. Character counts, budgets, spec names and line numbers go after, or nowhere (2026-11-27). No session-coined labels in questions or reports: use plain product words or define it (2026-09-23, 2026-10-31). Do not narrate internal planning (2026-09-17).

## Messages and files that leave the session

- **Never send, reply to or forward email yourself**, even internally or with approved content: create a Gmail draft (`create_draft`, or a reply with `replyToMessageId`) and give Boris the link. Covers every channel that sends as him (2026-10-05).
- **Text Boris will send goes in the chat** to copy. No Slack reads, searches or drafts unless he asks, and only the sources he named (2026-10-19). A Slack message that must look personally written is left as a Slack draft (`slack_send_message_draft`, right thread), never sent for him, since the connector adds a "Sent using @Claude" footer. If he cannot find it, help find or recreate it (2026-11-26).
- **Show a reworded note before sending**: when Boris approves a note but changes its wording, write the new text in chat and wait for his yes, unless he gave the exact final text (2026-11-15).
- **Do not file your own deliverables** in Drive or any shared place unless Boris asked for that item. An instruction to save one thing does not cover your output, and an unanswered format or location question is not permission to pick a default. Leave it local and give the path (2026-10-30).
