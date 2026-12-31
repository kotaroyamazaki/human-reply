# human-reply

**Ask an AI to reply to someone and it repeats what they said, says it is thrilled, and closes with "don't hesitate to reach out". This Claude Code skill keeps replies short and plain and, with a few notes from you, in your voice.**

For any short message to a person: replies to reviews, comments, email, GitHub issues, Slack, thanks, apologies, saying no. Works in English and Japanese.

[日本語](README.ja.md)

## What changes

The same model (Sonnet) answering the same people.

| They wrote | Without the skill | With the skill |
|---|---|---|
| Review of an inn: "Far from the station. Wish there was a pickup" | Thank you for your feedback, and I'm sorry getting here from the station was a bother. We don't offer a pickup, but there is a bus that runs twice an hour. | We don't offer a station pickup, I'm afraid, but the bus runs twice an hour. |
| Apartment resident: "The garbage room wouldn't open and I had to go back and forth three times this morning. What is going on?" | I'm so sorry you had to make three trips this morning. The code was changed and I forgot to tell everyone, which is my fault; the new code will be in every mailbox today. | I'm sorry you had to make three trips this morning. That was my fault: the code changed and I forgot to tell everyone, and the new one is going into every mailbox today. |
| Apartment resident: "Please come to the get-together in January. We're doing hot pot!" | Thank you for inviting me, and hot pot sounds wonderful! Unfortunately I have work and can't make it to the January get-together, but I hope you all have a great time. | Thank you for inviting me! I have work, so I can't make it, but I hope you all have a great time over the hot pot. |

With a file of [voice notes](evals/voice/human-reply.md) it also picks up your tone and your true stories. It is told not to invent any that are not in the notes; still, read the text before you send it. (The example is in Japanese; see the [Japanese README](README.ja.md).)

## Install

```
/plugin marketplace add kotaroyamazaki/human-reply
/plugin install human-reply@human-reply
```

For another AI, paste the contents of [`SKILL.md`](skills/human-reply/SKILL.md) and [`languages/en.md`](skills/human-reply/languages/en.md).

## Use

- Ask for "a human reply to this review", "make this answer sound less AI", or "say no to this nicely". It writes the text. It never sends it.
- **Make voice notes.** Ask it to "make my voice notes" and paste three to five replies you wrote yourself. They live in `human-reply.md` in your working folder, or in `~/.claude/human-reply.md`.
- For a batch, [a small check](skills/human-reply/scripts/check.py) finds stock phrases and repeated shapes.

## The rules

1. Say one thing they do not know and can use. If there is none, a thank-you is enough
2. Answer first
3. Give back about as much as they gave: a quick thanks for a quick note, a warm line for a thoughtful one
4. Never make up experiences, promises or excuses

## Results

22 fictional messages (11 in each language), three models, three runs each: 198 pairs of replies (2026-12-31). Claude Opus compared each pair without being told which was which.

| Out of 198 | Without | With | No difference |
|---|---|---|---|
| Contains a stock phrase | 74 | 2 | |
| Looks more like a template | 110 | 47 | 41 |
| Says something the facts do not support | 15 | 8 | |
| **The judge would rather receive** | **121** | **69** | 8 |

**It depends on the model:**

| Without / with | Looks more like a template | Preferred |
|---|---|---|
| Haiku 5.5 | 55 / 2 | 27 / 37 |
| Sonnet 5.6 | 35 / 21 | 44 / 21 |
| Opus 5.6 | 20 / 24 | 50 / 11 |

- **It helps most with Haiku. With Opus it only made replies shorter and removed stock phrases; they did not look less templated.** With Sonnet and Opus the judge usually liked the plain model better, including the first example above.
- The judge is an AI, not people, and it also wrote a third of the replies. That said, in the [study this is based on](skills/human-reply/references/research.md), of replies to people with a problem, human readers also gave templated AI replies higher marks. Templates are pleasant.
- Unsupported claims are too few to be sure of, and uneven: with Haiku in Japanese they went up from 1 to 5.
- The stock phrase count uses nearly the same phrases the skill tells the model to avoid. It only shows that the rules were followed.
- Voice notes were tried on a few replies, not measured.

Messages and every reply are in [`evals/test`](evals/test); the method is [`evals/run.py`](evals/run.py). The rules were adjusted on [`evals/dev`](evals/dev), not on the messages measured here. After a review added safety rules, everything was measured again. One more message in the set, a bare insult, is left out because the skill advises not to answer it.

## When to use it, and when not

- **Good for**: your replies all look the same. You want to answer in your own words but there are too many. A made-up promise would cause trouble.
- **Not for**: a brand that wants the same polished warmth every time. Articles and other long text.
- Not for writing reviews as a customer or messages as someone else, and not meant to get past AI detectors.

## Add a language

Add one file to `skills/human-reply/languages/`: phrases to avoid, tone, examples, and patterns for the check. Contributions from people who use the language every day are welcome.

## License

MIT
