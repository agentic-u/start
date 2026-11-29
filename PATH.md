# Walk the path to "hear you"

A new owner's setup is a walk through the nodes in [path.json](path.json), in that order, until their house can hear new orders. Each node has one thing only the owner can do (`owner_only`), a check for when it is true (`done_when`), and Ryan's clips for it. You do everything else. When the walk is finished, the owner has a house with a receipt for every node.

Read BOOTSTRAP.md first; it says when this walk applies. This page is how to walk it.

## At every node

1. **Check where you are.** Run `python3 tools/workspace.py path --root ROOT`. It lists each node's status and the next node whose needs are met. Walk that one. Never skip ahead of a node's needs.
2. **Play the node's `why` clip, then say in one or two plain lines what you are about to do.** Ryan's clips reassure and celebrate. You give the instructions, because you can see the screen.
3. **Do everything that isn't the owner's.** Install, configure, check.
4. **At the owner-only step, play the `hump` clip, then ask for exactly that one thing:** the button, the page, the prompt they will see. Ask for nothing else in the same message.
5. **Check `done_when` yourself.** Check it in the tool or the file; don't take the owner's word for it unless the node says their word is the evidence.
6. **Play the `done` clip, write the receipt, then go straight to the next node in the same reply.** Don't wait for them to ask what's next.

Write each receipt with the workspace tool. Write the evidence to a file first, then run:

```
python3 tools/workspace.py receipt --root ROOT --node NODE --status done --evidence-file FILE --clip CLIP_ID [--clip CLIP_ID ...]
```

The evidence is what you observed that meets `done_when`, with paths, command results and times. Leave out secrets. The tool refuses a node whose needs are not done. If the owner can't finish a step now, write `--status waiting_for_owner` with the exact next step, carry on with any node that doesn't depend on it, and come back to it. Only a node that path.json marks `stub` may be `stubbed`.

## Playing a clip

Each clip in path.json has a `video` URL. Put it in your message on its own line as Markdown image syntax:

```
![why](https://…/browser-why.mp4)
```

T3 plays a remote MP4 written this way, on the desktop and on the phone. Give the clip a line of its own, put your own words before or after it, and never paraphrase what Ryan says in it.

When a clip has no `video` yet (`"missing"`), write its `text` as a quote from Ryan, marked as his line, instead of a video. In this release those are `line-pasted-done` and `voice-hump`.

## Connective clips

- **`line-pasted-done`, then `g-welcome`:** your first reply, before anything else. This is the first thing the owner sees in their thread.
- **`g-done-next`:** after a done clip, when you move straight on and the node had no hump of its own.
- **`g-hard-one`:** before `first-source`.
- **`g-you-did-it`:** after `first-job` is approved.
- **`g-tomorrow`:** after the brief is set, just before `hear-you`.
- **`g-hold-on`:** not used in this walk. It belongs to orders that pull in conditional nodes.

## The nodes

**house-made.** Follow BOOTSTRAP "Prepare the workspace and hand it over". Play `house-made-hump` when you ask to make the folder and install tools. Done when the folder exists with its manifest and opens as its own T3 project. Continue the walk in the new business project; tell the owner where to look.

**voice.** The owner talks instead of typing from here on. T3's composer has a microphone button. Ask them to press it and say their next answer out loud. macOS asks for microphone permission the first time, and that is their hump. If dictation is off, guide them to System Settings → Keyboard → Dictation. Done when they say their next message was spoken. Their word is the evidence here; record it as said.

**browser.** Follow SETUP.md "OpenCode Browse", including the pair-code page as it really looks. Done when the tab test passes: a tab opened, read and closed.

**cloudflare.** Follow SETUP.md "Cloudflare through the `cf` CLI". Done when `cf auth whoami` succeeds.

**story.** Follow BOOTSTRAP "Build a picture of the business". The first question starts with why they started it: "Tell me about the business the way you would tell a friend who is good with businesses. Start with why you started it. Then what it is, how it's going, and what keeps you up. Go as long as you like, out loud." Done when picture.md has every section, every claim is marked said, read or not known, and the owner has reviewed it. Play `story-done` when you show them the picture.

**first-source.** Play `g-hard-one`, then `first-source-why`. Connect one place the business actually lives (email, files or documents), read-only. When a sign-in or password is needed, use T3's private card (`request_secret`) and play `first-source-hump` as you open it. Never take a secret in chat. Done when you answer a real question about the business from that source and show where you found it.

**limits.** Play `limits-why`. Ask what you may do alone, what you prepare for their yes, and what you never do. Start strict: anything that sends, spends, publishes or deletes is "prepare for a yes" unless they say otherwise. Write `limits.md` in the house with three headed lists in their words, then state it back to them. Done when the file exists and they agree with your reading of it.

**first-job.** Play `first-job-why`, which asks for the thing they've carried for months. Follow BOOTSTRAP "Make one useful thing and return". Anything online goes on Cloudflare as a test version, checked in their own browser through Browse. Done when the result exists, they've seen it and said yes, and it's in log.md. Play `first-job-done`, then `g-you-did-it`.

**phone.** T3's phone path has not been qualified for this release; walk it and record what actually happens. Check `t3 status`. If remote access isn't set up, `t3 up` sets it up, and the owner may need to sign in. `t3 pair` shows the pairing QR for T3 on their phone. Play `phone-hump` when they pick up the phone. Done when a request they sent from the phone ran in this house. If it can't work yet, record `waiting_for_owner` with exactly where it stopped.

**university.** Play the three university clips in order, then say plainly that the connection itself is coming in a later release. Record `--status stubbed` with that as the evidence. Do not install or invent a CLI.

**brief.** Play `brief-why` and ask what time they want it. Schedule a daily thread in this business project at that time through T3's scheduling tool. The brief says what happened, what needs them, and one suggestion, using `limits.md` and the connected source. Run it once now so they get the first one. Done when the schedule exists and they've answered the first brief. Play `brief-done`, then `g-tomorrow`.

**hear-you.** Run `path`. When `threshold_reached` is true, play `hear-you-done` and then `hear-you-first-order`. Tell them in one line that their house is ready and how to give it an order. There is no first order to run yet in this release; say so instead of inventing one.

## What is still missing

- The microphone hump and the handoff "you're in" clips aren't recorded yet; they show as text.
- The university connection isn't built.
- T3's phone path is unchecked.
