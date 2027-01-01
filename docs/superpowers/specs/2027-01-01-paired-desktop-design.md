<!-- Copy of the design Van approved on 2027-01-01. Not built; meant for the last stage. The living version: https://claude.ai/artifact/VprQkFXW7tMZ79JPt1eEWn . Research: https://claude.ai/artifact/Q7WKbjeegigjQhVnP66HqG -->

# Design: vault models on a paired desktop

Jan 1, 2027 · @Van Campbell

The chat app gets a Devices page where you pair a second desktop and send it chosen vault models. You can then pick that desktop in any chat and run a model there. A small helper program does the work on the second desktop. Van approved it on January 1, 2027. Nothing is built, and it is meant for the last stage.

The findings behind it are in [the research write-up](https://claude.ai/artifact/Q7WKbjeegigjQhVnP66HqG).

## Goals

- Send chosen vault models to another desktop from the chat app, with every file checked on arrival.
- Choose the device and the model for a chat, and always see which machine answered.
- Work the same at home and away, over your own Tailscale network.
- Leave room for a small model and a big model working together, then for splitting one model.

**Not in this design:** a second copy of your chats, other people’s computers, rented cloud machines, Mac or Linux helpers, and choosing the device automatically.

**It has failed if** a private chat reaches a machine you did not pair, an unchecked file is ever run, or the chat quietly answers from a different machine than the one you picked.

## Approaches considered

| Approach | Trade-off | Result |
| --- | --- | --- |
| Our own helper program | Most work, but gives both the Send button and the device picker | You chose this on January 1 |
| Link two llama-swaps | Least work, but files are copied by hand and load status is unproven | Not chosen |
| LM Studio’s LM Link | Ready-made, but leaves out your vault and chat app | Not chosen |

## What you would do

**Set up the second desktop once**

1. Install the project, llama.cpp, llama-swap and Tailscale there, signed in to your Tailscale account.
2. Start the helper. Its window shows a one-time code.
3. In the chat app on your main PC, open Devices, pick the desktop from the list and type the code.

**Send models**

```
Send models to Second desktop                 212 GB free

  [x] Gemma 4 E4B      already there, checked
  [x] Qwen3.5 9B       5.9 GB
  [ ] Another model    may not fit its graphics card

                                  [Cancel]  [Send 1 model]
```

The sizes and names in these sketches are examples.

**Chat**

```
Run on: [Second desktop v]    Model: [Qwen3.5 9B v]
...
Ran on: Second desktop
```

## How the two machines talk

The chat app always makes the call and the helper only answers. Your main PC opens nothing new, and the helper cannot ask it for chats or files.

| Part | Runs on | Job |
| --- | --- | --- |
| Chat app | Main PC | Keeps chats, projects and the vault. Sends models, asks for loads, shows answers |
| Helper | Second desktop | Receives and checks files, keeps its own vault folder, loads models, passes answers back |
| llama-swap | Each machine | Starts and stops models, as today. Reachable only from its own machine |
| Tailscale | Both | Encrypts the connection and proves the machine is on your account |

The helper offers only these actions: pair, report status, receive a file, remove a model, load, unload and answer. It has no action that runs a command or reads other files.

## Pairing and locks

- The code follows today’s rules for phones: 8 characters, 5 minutes, one use, and it ends after 5 wrong tries.
- Pairing gives the chat app a long random key for that one helper. Every request needs the key and your Tailscale account.
- The helper keeps only a scrambled form of the key. The chat app keeps the key in Windows’ protected storage, never in the repo or a log.
- A helper obeys one main PC at a time. Either side can end the pairing, and that stops anything running.
- Both programs state a version. If they do not match, the chat app says which one to update and does nothing else.

## Sending a model

1. The chat app sends the list of files with their sizes and fingerprints, and the model’s settings card.
2. The helper refuses if the disk would be left with less than 5 GB free, the limit “Add model” uses today.
3. Files go across in pieces. After a break, sending continues from the last complete piece.
4. The helper works out each file’s fingerprint itself and runs the vault’s other safety checks. A file that fails is deleted.
5. The model appears in the device’s list only when every file has passed.

- Only models in the vault can be sent. A model found only in D:\\models shows “Add to vault first”.
- Nothing is sent without your press. Removing a model from the vault never removes it from the other desktop.
- The first version copies from your main PC only. Downloading straight from Hugging Face can follow, because imported models need the copy anyway.

The settings card decides how a model is started, so the helper checks it with the same rules the chat app uses today and refuses one that breaks them. Settings tuned for your 12 GB card are kept at first. Using a bigger card’s extra room, such as longer chats, is a change to the card that you approve.

## Running a chat there

- **Each message goes to the device picked for that chat.** New chats start on this PC.
- **The full conversation is sent each time**, along with any project text it needs. The helper keeps none of it after answering and writes none of it to a log.
- **No silent switching.** If the desktop is off or busy, the chat says so and offers “Try again” and “Run on this PC”.
- **A lost connection ends the answer** with what had arrived. It is never sent again by itself.
- **Each machine has its own queue**, so one can load or answer while the other is working.
- **Phone and laptop** can pick a device that is already paired. Pairing, sending and removing stay on the main PC.
- **The record of each call** names the machine, so runs on both can be compared later.

## Private chats and code

Private chats and private code may run on every desktop you have paired. You decided this on January 1. Pairing is the permission, so there is no separate switch.

- The pairing screen says this before you finish: “Private chats and code can run on this desktop.”
- Private text may go to this PC or a paired desktop, and nowhere else. Cloud models stay blocked for it, as today.
- The check sits at the one place where messages are sent, and refuses when it is unsure. A test must show that private text cannot reach an unpaired machine, a removed one or a cloud model.
- “Private, stays on this PC” changes to name the machine you picked.
- The project brief’s rule about private code needs one added line: it may also run on a desktop you paired.

## Home, away and asleep

- At home, Tailscale normally connects the two machines directly. Away from home it may use a slower relay, and the Devices page shows which one is in use.
- Sending a model over a relay asks first, because it could take hours.
- The helper keeps its desktop awake while it is turned on. Waking a sleeping desktop is left for later.
- NordVPN stays off on both machines, as today.

## Build order

Each step is its own pull request and ends with a check you can see.

| Step | What it adds | It passes when |
| --- | --- | --- |
| 1. Pair and send | Helper, Devices page, file copy | A model arrives checked, a broken copy continues, and a damaged file is refused |
| 2. Run there | Device picker, loading, answers, private check | The same chat works on both machines, and the private test passes |
| 3. Small and big model together | Small model handles quick chat and legwork, big model plans and does the hard work | It beats the big model alone on quality or time, on a fixed set of tasks |
| 4. Split one model | One model over both machines, for models too big for either | A model that fits on neither runs at a speed you find usable |

Steps 3 and 4 each get their own short design, because they depend on the card you buy. Step 3 also tests your original idea, the small model directing the big one. Step 4 stops if the speed is not usable.

Steps 1 and 2 can be built and tested with a stand-in for the second desktop. A final check needs a real second Windows PC.

## Left to the builder

Piece size, screen layout details, file and table names, the helper’s port and how often status is refreshed. New tests go in the one test cases spreadsheet.

## Calls I made for you to check

- The code appears on the second desktop and is typed into the chat app, because the second desktop is the one being opened up.
- The helper obeys one main PC at a time.
- Only vaulted models can be sent, and only by copying at first.
- The second desktop runs Windows.
- The chat never moves to another machine by itself.
- Tailscale is required even at home. If you would rather not depend on it there, the helper needs its own encryption, which is more work.
