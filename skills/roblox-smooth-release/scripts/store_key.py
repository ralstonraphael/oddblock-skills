"""Mac only. Opens a small window where the owner pastes the read-only key, and saves it in the Keychain.
The key is never printed, never in a command line and never in the chat. Run: python3 store_key.py"""
import re, subprocess, sys

ITEM = "roblox-analytics-key"
ASK = '''on run argv
activate
set r to display dialog (item 1 of argv) default answer "" with hidden answer with title "Roblox read-only key" buttons {"Cancel", "Store"} default button "Store" cancel button "Cancel" giving up after 1700
if gave up of r then error "timeout" number 7
return text returned of r
end run'''

def looks_like_key(text):
    return bool(re.fullmatch(r"[A-Za-z0-9+/=_-]{40,3000}", text))

def main():
    text = "Click this window, press Cmd+V, then Store.\n\nThe key goes straight into your Keychain. Nobody else sees it."
    for _ in range(4):
        r = subprocess.run(["osascript", "-", text], input=ASK, capture_output=True, text=True)
        if r.returncode: sys.exit("nothing stored: the window was cancelled or timed out")
        key = "".join(r.stdout.split())
        if looks_like_key(key): break
        text = "That was not a key. Click Copy Key To Clipboard on the Roblox page, click this window, press Cmd+V, then Store."
    else: sys.exit("nothing stored: no key was pasted")
    subprocess.run(["security", "-i"], input=f'add-generic-password -U -a owner -s {ITEM} -w "{key}"\n', capture_output=True, text=True)
    back = subprocess.run(["security", "find-generic-password", "-s", ITEM, "-w"], capture_output=True, text=True).stdout.strip()
    if back != key: sys.exit("nothing stored: the Keychain did not keep the key")
    if subprocess.run(["pbpaste"], capture_output=True, text=True).stdout.strip() == key: subprocess.run(["pbcopy"], input="", text=True)
    print(f"stored, {len(key)} characters")

if __name__ == "__main__": main()
