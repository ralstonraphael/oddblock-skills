# Fixing several causes with agents

Collect and rank first. An agent without the ranked ledger guesses from the code.

## Lanes

- One lane per cause from the ledger. Two agents never own the same script.
- Agents work on a read-only copy of the scripts and hand in a patch. One lead applies patches, one at a time, and measures after each.
- Studio is a single shared window. Agents test offline first, take short turns, and give the turn back even after an error.
- Usual lanes: assets and settings, joining, object bursts during play, script time, memory, interface errors, server and saves.

## Brief for one agent

Fill in every line. If a line has no answer yet, find the answer before you start the agent.

    CAUSE:      one ledger row, with its error text or frame numbers
    PLAYERS:    how many sessions, which devices, which versions, at which second of play
    READ:       the ledger, the script folder, the notes that matter
    YOURS:      the scripts this lane may change
    DO NOT:     publish, save, upload, change experience settings, message anyone, print keys, silence a message instead of fixing its cause
    ASK FIRST:  anything that changes looks, prices, odds or sounds goes in a separate patch for the owner
    PROOF:      the same measurement before and after, under a minute to run
    HAND IN:    patch, report of at most 50 lines: cause with file and line, what was run, what was only read, how to test it, how to switch it off
    STOP:       after two fixes that did not move the number, report back

"Nothing worth changing" is a valid result, with the evidence.

## Putting it together

1. Read each patch against its proof. A report is a claim until the measurement repeats.
2. Apply one patch, measure, then the next. Two patches at once hide which one helped.
3. Run the whole play test once at the end, since patches that pass alone can clash.
4. Fill in the ledger verdicts and run the gate.
