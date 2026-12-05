# DeviceHub: shared test handhelds

[DeviceHub](https://github.com/Knifethrower/DeviceHub) is an optional desk-side hub for the handhelds you test
on: one shared SSH connection per device, locks the user approves, installs through the device's PortMaster,
screenshots and frame rates. Each user has their own checkout, so its folder is never assumed.

## Setup: find the folder

Do this the first time a task needs a device (install, run, logs, screenshot, fps):

1. Use `DEVICEHUB_DIR` if it is set, else the one line in `~/.config/r36s-port-perf/devicehub-dir` (the installer
   writes it). The value `none` means the user doesn't use DeviceHub: don't ask again.
2. If neither exists, **show a decision pop-up** (the agent's question tool, e.g. AskUserQuestion; ask in chat
   only if there is none): "Where is your DeviceHub folder?" with the options "Enter the folder" (typed by the
   user) and "I don't use DeviceHub". Offer a folder you found as a choice, but never pick it for them.
3. Check that the folder holds `devhub.py`. If it doesn't, say so and ask again.
4. Save the path, or `none`, to the file above.

Don't install or start DeviceHub, or add its hooks, unless the user asks.

## When it is configured

Run `python "<folder>/devhub.py" agent-guide` and follow it: it is the authority on the rules. The essentials:
- Use `devhub` for every device. No SSH of your own, and never ask for a device password.
- Take the lock before changing anything (`devhub acquire DEV "purpose"`); read-only looks use `run DEV --ro`.
- Install port zips with `devhub install DEV game.zip`, not `scripts/pm_package.py install`.
- Leave the front end running, then `devhub release DEV`.
- Never approve your own requests or change DeviceHub's settings.
