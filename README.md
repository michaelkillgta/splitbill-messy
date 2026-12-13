# SplitBill

A small service that tells a group who pays whom after dinner. This starter runs. The settlement is wrong.

You are going to repair it with VS Code, Cursor, or Claude Code. You do not need a Logitech account or an MX Keypad. The instructor uses a keypad. You use the keyboard.

Git, Python 3.11 or newer, and a GitHub login are assumed. That setup is in [STARTER.md](STARTER.md).

## Get your own copy

A **fork** is your copy of the project on GitHub. A **clone** is that copy downloaded onto the laptop. The scoring during the session uses your fork. Fork this repository, then clone **your fork**. Do not clone this repository and push somewhere else. Type:

```bash
gh repo fork akhilmadhumenon/splitbill-messy --clone
cd splitbill-messy
```

`cd` means "go into this folder." The folder is named `splitbill-messy`, in the place the terminal was already sitting, usually your home folder.

On Windows, run this in Git Bash, which is installed with Git. If `python` is not found, use `python3` for the virtualenv line.

A **virtual environment** is a private toolbox for this one project. Create it with your Python command:

```bash
python -m venv .venv
```

If your Python command was `python3`, type `python3` instead of `python` in that line.

Turn the toolbox on. This line is the same in Terminal and in Git Bash:

```bash
source .venv/bin/activate
```

This worked when the start of the line shows `(.venv)`. After that, `python` works on every laptop.

Each new terminal window starts with the toolbox off. During the session when you open Terminal or Git Bash, go into `splitbill-messy`, and run that activate line again before any `python` or `pytest` command.

Install the pieces the program needs. This can take a few minutes.

```bash
pip install -r requirements.txt
```

This worked when the terminal is waiting again and the last lines are free of an error.

The website address of your fork looks like `https://github.com/` plus your username plus `/splitbill-messy`. Write it down. You will paste it on the scoring platform.

## See the wrong dinner bill

Asha paid ₹100.00 for Dev, Rhea, and Asha, in that order. The bill is split into whole rupees. ₹100 does not divide into three whole rupees, so one rupee is left over. Each leftover ₹1 goes to the next earlier name. Dev is first, so Dev owes ₹34.00. Rhea owes ₹33.00. Both pay Asha.

Run:

```bash
python -m app.demo
```

The program prints a settlement. The amounts will differ from ₹34.00 and ₹33.00. That wrong answer is what you are here to see.

A **test** is a small check the computer runs by itself. Run the checks that ship with the starter:

```bash
pytest
```

This worked when the last line includes `2 passed`. The checks pass while the settlement is wrong. The checks are too weak to notice. On Saturday you will add stronger ones. Leave the code as it is tonight.

## Read the rules once

[SPEC.md](SPEC.md) is the contract: the rules the program must follow. Open that file and read it once. The same rules, in plain language:

Amounts look like `"100.00"`. The split uses whole rupees. Each leftover ₹1 goes to the earlier names. The person who paid is owed the full amount, then owes their own share like everyone else.

A missing group is status **404**, which means "that group does not exist." A bad amount, a person who is not in the group, or a blank name is status **400** or **422**, which means "the answer is no." A crash is status **500**. A bad amount must stay a refusal.

`O'Brien` is a real name. Store it with the apostrophe.

Leave out `participants` to split an expense across the whole group in the group's order. If you include it, list one
or more distinct group members in the order you want to split the expense. Sending `[]` or `null` returns **422**.
Paying only for yourself creates no transfer.

Three of those rules have no starter test: an expense that leaves out participants, a person who is not in the group, and an empty name. Tests you write for them raise the coverage part of the score.

## Open one editor

An **editor** is the app where the code stays open, with an assistant beside it. Install one.

- You already use VS Code with Copilot, Cursor, or Claude Code: stay with that one.
- You have none: install [Cursor](https://cursor.com). In Cursor, choose File → Open Folder, and choose `splitbill-messy`.

VS Code's assistant is Copilot, on the file you have open, and it may ask you to pay for GitHub Copilot. Claude Code is the same kind of assistant from the terminal, and it may ask you to pay for Claude. The install steps are on [Claude Code's setup page](https://code.claude.com/docs/en/setup). One editor is enough.

Sign in if the editor asks. Open the assistant panel and confirm you can type in it.

A **prompt** is a note you type to that assistant. During this session, the note comes from SPEC.md.

## What the score means

The score is out of 100. The starter is under 40. The repairs from the session clear 70.

- **Your tests, 45.** How much of the program in `app/` your own checks touch. Coverage at or below 40% scores 0. Touching all of it is the full 45.
- **Contract, 30.** Hidden checks of the rules in SPEC.md. You never see those checks. The starter passes 3 of 10.
- **Shape, 25.** Tidiness. Lines that are too long, and functions that are too long or too tangled, lose points. Four style findings, or two functions past the limit, score 0 for that part. You do not study this tonight.

**Push** means sending the copy on your laptop back to your fork on GitHub. During the session, after the repair, you push. The fork has to be public. The checker scores the default branch. Then you open [the checker](https://baseline-production-3bfd36c9.up.railway.app) and paste your public fork link and the city `blr`. The checker copies that fork and scores it. You get the score and a few hints. The leaderboard ranks each person by their latest score. A new check replaces the previous one. It does not show you the reference solution. It does not run a workflow file from your fork.

If the page is down, open an issue on the original repository, `akhilmadhumenon/splitbill-messy`, and choose **Score my fork**. Paste the same link and city.

## When we say pull, pull

**Pull** means taking a small update from the original project into your fork. During the workshop the starter gains one rule change. You will fetch that change into your own copy. Your fork stays yours. You do not receive anyone else's fork.

The commands will be on the screen. Wait for them.

## You are ready when

- The demo ran, and the amounts were not Dev owing ₹34.00 and Rhea owing ₹33.00.
- `pytest` passed.
- The `splitbill-messy` folder is open in one editor, and the assistant panel opens.
- You read [SPEC.md](SPEC.md) once.
- The laptop you used is the one you are bringing.

The onboarding deck is in [onboarding/deck.md](onboarding/deck.md) and [onboarding/index.html](onboarding/index.html). Open the HTML file in a browser. Arrow keys move between slides.
