#!/usr/bin/env python3
import subprocess
import os
import sys
import json
import base64

# region EOS Script Helpers
def WriteFile(filePath, contents, binary=False):
    filePath = os.path.realpath(os.path.expanduser(filePath))
    os.makedirs(os.path.dirname(filePath), exist_ok=True)
    with open(filePath, "wb" if binary else "w", encoding=(None if binary else "UTF-8")) as file:
        file.write(contents)
def ReadFile(filePath, defaultContents=None, binary=False):
    filePath = os.path.realpath(os.path.expanduser(filePath))
    if not os.path.exists(filePath):
        if defaultContents != None:
            return defaultContents
    with open(filePath, "rb" if binary else "r", encoding=(None if binary else "UTF-8")) as file:
        return file.read()
def RunCommand(command, echo=False, capture=False, input=None, check=True, env=None):
    result = subprocess.run(command, capture_output=(not echo), input=input, check=check, shell=True, text=True, env=env)
    if capture and not check:
        return (result.stdout + result.stderr).strip(), result.returncode
    elif capture:
        return (result.stdout + result.stderr).strip()
    elif not check:
        return result.returncode
    else:
        return
def PrintWarning(message):
    print(f"\033[93mWarning: {message}\033[0m")
def PrintError(message):
    print(f"\033[91mERROR: {message}\033[0m")
def Serialize(obj):
    return base64.urlsafe_b64encode(json.dumps(obj).encode("utf-8")).decode("utf-8").rstrip("=")
def Deserialize(text):
    text += "=" * (4 - (len(text) % 4))
    return json.loads(base64.urlsafe_b64decode(text.encode("utf-8")).decode("utf-8"))
# endregion

def Main():
    state = { "task": "unshare", "uid": os.geteuid(), "gid": os.getegid(), "env": dict(os.environ) }

    sys.argv = sys.argv[1:]
    if len(sys.argv) > 0:
        state = Deserialize("".join(sys.argv))

    if state["task"] == "bind":
        RunCommand(f"mount --make-private /")
        RunCommand(f"mount --bind /token_guard/profile_finlaytheberry/ /home/finlaytheberry/.mozilla/")
        RunCommand(f"mount --bind /token_guard/config_finlaytheberry/ /home/finlaytheberry/.config/mozilla/")
        RunCommand(f"mount --bind /token_guard/cache_finlaytheberry/ /home/finlaytheberry/.cache/mozilla/")
        uid = state["uid"]
        gid = state["gid"]
        RunCommand(f"sudo -E -u \"#{uid}\" -g \"#{gid}\" /usr/lib/firefox/firefox", env=state["env"])
        return 0
    else:
        state["task"] = "bind"
        RunCommand(f"pkexec unshare --mount python3 \"{os.path.realpath(__file__)}\" \"{Serialize(state)}\"")
        return 0

sys.exit(Main())