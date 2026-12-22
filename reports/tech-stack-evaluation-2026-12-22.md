# Tech stack evaluation — Higgsfield, Eyes On, SendBlue, ElevenLabs, Halos

**Date:** 2026-12-22 · **For:** Ethan
**All pricing read from vendors' live pages on 22 December 2026.**

---

## The short version

| | Verdict | Pilot cost |
|---|---|---|
| **Eyes On Studio** | **Yes — one scoped project, references checked first** | $2,500–7,500 for one video |
| **Higgsfield** | **Yes — narrowly.** B-roll generator feeding a human edit, not a studio replacement | $19 for one month |
| **ElevenLabs** | **Yes for narration. No for the phone line** | $11 first month |
| **SendBlue** | **No, as pitched** — but the channel idea is good and there is a safe version | $0 to test mechanics |
| **Halos** | **Cannot assess — send me the URL** | — |

---

## 1. The video: a human studio leads, AI fills gaps

**Higgsfield is a shot generator, not an editor**, and that distinction decides the question.

It is a front end over ~35 third-party models (Seedance, Kling, Nano Banana), producing up to 4K
and 45-second clips. Starter is $19/month for 270 credits; Plus runs $59/month. **What it cannot
do is the thing you actually described.** The "modern flow and transitions" you liked in that
reel lives almost entirely in the edit — pacing, cuts on the beat, typography, sound design.
AI generates clips. It does not cut them.

Three specific limits that matter here:

- **On-screen text is unreliable.** No current generator renders legible text in video. Every
  rate claim, lower third and the company name itself gets added in post regardless.
- **Shot-to-shot consistency is the weakest point**, and a fast-cut edit needs many shots that
  look like the same world.
- **Since 1 June 2026 Meta automatically detects and labels ads made with third-party AI tools.**
  An "AI info" badge on an advertisement about repatriating someone's loved one is itself a
  message, and not a helpful one.

**And one contractual point worth knowing.** Higgsfield's terms §12 is a **one-way indemnity** —
CSI defends and covers Higgsfield for claims arising from output, with no vendor indemnity for
IP or likeness claims. Adobe, Google and OpenAI offer the opposite at enterprise tier.

**Eyes On Studio is the right shape of vendor**, with one real caveat. They are a motion design
studio in Tbilisi, working remotely. Monthly packages run $1,450 / $3,100 / $5,400; project work
is quoted, with budget bands on their form reaching $7,500+. Turnaround is a few weeks for a
launch video.

**The caveat: they have essentially no independent footprint.** No Clutch, DesignRush,
TechBehemoths or Manifest profile. No third-party reviews, no named team members. The "80+
clients, 1,200+ projects" figures are self-reported and unverifiable. That is not evidence of a
problem — plenty of good small studios have no review profile — but it means **call references
before committing money, and pay in milestones.**

**One thing to put in writing at kickoff.** Their client logos are crypto, fintech and SaaS.
That market rewards exactly the energetic, punchy register this one rejects. The tone
constraints need to be in the brief, not discovered in round two.

### What I would actually do

1. **Eyes On owns the deliverable** — script, edit, typography, sound, pacing, final QC.
2. **No AI-generated humans, caskets or remains. None.** The failure mode here is not an ugly
   frame; it is an uncanny face or a subtly wrong detail in an ad about moving someone's mother,
   circulating in a small professional community.
3. **Higgsfield is fine for abstract motion, route and map animation, and aircraft B-roll where
   nothing is identifiable.** Licensed stock aviation footage is often cheaper and safer.
4. **Never put a decedent or family name into any generation prompt.** A prompt is a third-party
   API call.

**Worth noticing:** CSI's strongest selling points — no booking fee, no interline departments,
eight gateways, consulate depth, 24/7 named agents — are **claims and numbers**. Those are
typography and voiceover. None of them is solved by video generation. That is the clearest
argument for putting the budget with the editor.

---

## 2. SendBlue: good channel idea, wrong payload — and there is a fix

**The instinct is right.** Funeral directors live on their phones, and inbound-first fits
perfectly: the director texts, and SendBlue's AI Agent plan allows unlimited replies within 24
hours of their last message — which covers a quote exchange exactly. $100/month per line, no
per-message fees. Free sandbox to test.

**The problem is what would be in the messages.**

There is no official Apple iMessage API. SendBlue runs on **real Apple hardware and Apple IDs
that they control** — meaning SendBlue is a party to the conversation. Apple's end-to-end
encryption guarantees nothing about SendBlue's own visibility; plaintext passes through their
infrastructure.

So a booking request containing a decedent's name and shipment details would sit in plaintext on
a third-party vendor's Mac, plus on the director's personal iPhone and in their iCloud backup.

**And the governance documentation is not there:**

- **No published privacy policy** — `sendblue.com/legal/privacy` returns 404
- **No published terms, and no DPA** behind the words "DPA ready"
- **No stated retention period for message content, anywhere**
- **No subprocessor list, no data-location statement, no statement on training use**

They do claim SOC 2 Type 2 and offer a separate dedicated HIPAA instance. But absences are the
issue, not bad answers. Apple's terms are also a genuine grey area — sources conflict, Apple has
taken no action as of September 2026, and SendBlue makes no claim of Apple endorsement. The
sanctioned route is **Apple Messages for Business**, free to register, but limited to brand
owners with Apple approval.

### The version that works

**iMessage carries a notification and a link. The data stays in the portal.**

> *"Your quote for the Miami–Bogotá shipment is ready. Open the portal →"*

The director gets the convenience of texting. The names, the shipment details and the documents
never leave CSI's own system. **And it doubles as portal adoption**, which is the thing Kyri and
Alex need anyway.

That is worth piloting. The version where booking details flow through iMessage is not.

---

## 3. ElevenLabs: yes for narration, no for the phone

**Narration is a clear yes and it is cheap.** Creator is $22/month ($11 first month) and unlocks
Professional Voice Cloning plus the commercial license. Webinar voiceover, the brand video VO,
explainer narration — output is reviewed before anyone hears it, so a mistake gets caught in the
edit.

**What a custom brand voice actually requires:** one of your own people records **2–3 hours** of
clean audio, verifies as themselves by voice captcha, and waits 3–6 hours for fine-tuning. **You
can only clone your own voice** — ElevenLabs will not let you clone someone else's even with
consent. So this is a real commitment from a named person, and they should understand an
irrevocable model of their voice will exist.

**Two contract terms to act on before the first upload:**

- The content license ElevenLabs takes is **"perpetual and irrevocable"** (§4(d)).
- Content may be used to improve their services. **You can opt out of training — but the opt-out
  is not retroactive.** So opt out on day one, before anything is uploaded.
- HIPAA BAAs and custom DPAs are **Enterprise-only**, so no operational data goes near it on a
  self-serve plan.

**The phone line is where I would stop.** Technically it works — Agents start at $22/month for
275 minutes, $0.08/minute overage, carrier billed separately.

**But CSI's loudest differentiator is "24/7/365 live, named agent coverage — not a call center,
not a ticketing queue."** Putting a synthetic voice on the phone attacks the single claim that
wins deals. A funeral director calling at two in the morning about a repatriation has a problem
a cloned voice cannot solve, and the discovery that the named agent is synthetic would cost more
than the labor it saves.

There is a narrow defensible use — after-hours routing that identifies itself as automated and
hands to a human fast. It should never be described as agent coverage.

---

## 4. Halos: I need the URL

Your description — "context and artifact layer for company data" — does not match anything I can
confirm. Three candidates, and I would rather ask than describe the wrong company:

- **heyhalos.com** — an AI workspace and CRM with video and voice studios. $19–$99/month. **This
  is a CRM plus AI media suite, not a context layer.** No funding, team or launch date published.
- **halos.sh** — "a personal AI context layer, memory store and agent harness for Mac." Matches
  "context layer" exactly, "artifact" not at all, and it is **explicitly personal — no team or
  business features.** Free, or $20/month Pro.
- **holobase.dev** — "the agent context layer for all your companies knowledge," with a
  read-only filesystem over every synced **artifact**. **This matches your description on both
  nouns** — but it is spelled Holo, not Halos. Open source, free to $849/month.

**Which one did you mean?** If it is Holo, that is a real evaluation worth doing. If it is one of
the other two, the maturity signals are poor enough that neither should hold company data of
record yet.

---

## The cross-cutting rule

Higgsfield, SendBlue and ElevenLabs all receive whatever gets typed into them. **Decedent names,
family contact details and certificate contents may never reach any of them.**

For Higgsfield and ElevenLabs that costs nothing — no operational data needs to go in. **SendBlue
is the only one where the payload *is* the operational data**, which is why it is the only one
that needs the use case rearchitected rather than just handled carefully.

---

## What I would commit to in January

| Action | Cost | Why now |
|---|---|---|
| Scope one brand video with Eyes On, references called first | $2,500–7,500 | Needed for the webinar opener and the Facebook ads |
| One month of Higgsfield Starter, to test B-roll only | $19 | Cheap way to learn whether it earns a place |
| ElevenLabs Creator, opt out of training on day one | $11 | Webinar and video narration |
| SendBlue free sandbox, notification-only design | $0 | Proves the channel without the exposure |
| Halos | — | Blocked on identifying the product |
