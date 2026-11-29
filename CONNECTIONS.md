# Phone and voice

Offer both prominently after the house exists. Neither requires a first job or university sign-in; neither blocks useful work.

## Your staff from your phone

Explain the payoff: the laptop works while they direct, check and review from the phone. The laptop must stay awake, running and connected; this is not cloud execution.

Inspect the installed T3 release's supported connection/pairing tools or Settings → Sharing & access. Read actual controls/help before giving directions. Where supported, staff checks `t3 status`, uses `t3 up` for missing remote access and `t3 pair` for the pairing surface. Show the actual QR using a supported private pairing surface, not a copied secret in chat or a public view. The owner installs/opens the official T3 phone app and does its sign-in/pairing steps.

Ask for a harmless request from the phone into the house: “tell me what is ready here.” Verify arrival/execution in the intended project before claiming phone control. Save the non-secret observation. On failure retain where it stopped and the next step, and keep working here.

## Speak your next reply

Point to the actual T3 composer microphone when their release has one. Encourage a messy spoken reply instead of a perfect prompt. The owner grants microphone permission. If unavailable, inspect platform dictation before suggesting it; on macOS it may be System Settings → Keyboard → Dictation. Don't install another voice service by default.

The owner's report that the message was spoken is evidence of what they said, not independent audio telemetry. No recording prerequisite or forced provider change.

T3 caps each recording at five minutes, then transcribes into the draft. Restarting the mic appends to the same message (Ryan's observed clarification, 2026-11-29). Encourage them to keep talking in five-minute stretches, then send when done; they don't have to send separate messages. ONBOARDING.md owns the full invitation and the local checklist. This limit was inspected in T3 b99dab9495e68c4b118c062a9a46d09c154aadaa, packages/client-runtime/src/voice-input/controller.ts (VOICE_RECORDING_LIMIT_SECONDS and recorder.record), controller.test.ts and stream.test.ts. Check the installed release if it behaves differently.
