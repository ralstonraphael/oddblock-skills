---
name: chat-voice
description: Draft or shorten a casual Discord, Slack or group chat message. Use for team updates, requests for feedback, quick questions and texts to friends.
---

# Draft a chat message

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Write one message the user can paste. Match their capitalization and phrasing. Keep the facts, names, dates and commitments they supplied. If a detail matters and is uncertain, flag it separately. Drafting leaves the message unsent.

- Put the point in the first line. Skip background that everyone in the channel already knows.
- Use ordinary verbs, contractions and short paragraphs. One line is fine for a direct request. If the draft passes 150 words, check what belongs in a linked doc.
- For an update, say what changed, who it affects and whether anyone needs to act. For an ask, name the action and deadline when known.
- For disagreement, point to the specific choice and explain the consequence in a sentence.
- Use plain bullets only for parallel items. Leave out headings, email sign-offs, forced enthusiasm, bold labels and stock greetings.

For [worked examples](references/examples.md), compare how the same facts sound in a memo and a chat. Read the result aloud and remove anything the sender would never say. To catch formal wording or heavy formatting, run `python3 scripts/check_chat.py draft.txt` from this skill's folder. Review flags in context and preserve literal names and quotes.

Return the finished text in one code block unless the user requested another format.
