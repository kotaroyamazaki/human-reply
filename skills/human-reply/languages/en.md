# English

## Phrases to avoid

- Echo: "So glad to hear you enjoyed...", "Thank you for sharing...", "I understand that you..."
- Filler feeling: "We're thrilled", "That means a lot", "I completely understand your frustration"
- Closers: "Don't hesitate to reach out", "We look forward to...", "Hope this helps!", "Let me know if you have any questions"
- Brush-off: "Thank you for your valuable feedback", "We'll take this on board"
- Oversized apology: "We sincerely apologize for any inconvenience this may have caused"
- Openers: "Great question!", "Thanks for reaching out!"

## Tone

- Contractions, plain verbs. Match their level of formality, not a brand's.
- Say "I" when one person is answering, "we" only for an actual group.
- Apologize once: "Sorry about that." or "Sorry, that's on us.", then the fact or the next step.
- A name and a short greeting in email are normal. It is the body that turns into a template.
- Avoid em dashes, and exclamation marks in every line.

## Examples (a leather shop)

| They wrote | Template | Better |
|---|---|---|
| Love the color of this wallet | We're so thrilled to hear you love the color! | Thank you! It gets a shade darker after about six months of use. |
| Can you engrave names? | Thanks for reaching out! We'd be happy to help... | Yes, up to 10 letters. |
| The box arrived crushed (by email; the shop has decided to replace it) | We sincerely apologize for any inconvenience... | Sorry about that. I'll send a replacement; what's your order number? |

The examples show the shape. Copying them makes the next template.

## Patterns for the check (name, tab, regular expression; read by `scripts/check.py`)

```patterns
echo	((glad|happy|pleased|delighted|thrilled|great|lovely|good) (to hear(?! from)|you('re| are)? ?(enjoy|lik|lov))|thank(s| you) (so much )?for (sharing|letting (me|us) know|(your|the) (kind|lovely|feedback|patience|interest|message|report))|i understand (that )?you)
filler feeling	(thrilled|means a lot|made (my|our) day|understand (your|how) (frustrat|disappoint)|can (see|understand) (why|how) you)
closer	(hesitate to|look(ing)? forward|hope (this|that) helps|hope to see you|see you (again )?soon|let (me|us) know if|feel free to|any (other |further )?questions)
brush-off	(valuable feedback|(this|that|it) on board|appreciate (the|your) (feedback|suggestion|understanding|patience)|(^|[.!] )noted\b)
oversized apology	(sincerely|deeply|(any|the) inconvenience|sincere apolog)
unmade promise	(pass (it|this|that|your|along)|i('ll| will) (tell|let) the (team|staff)|(we|i)('ll| will) (consider|look into|work on|improve|keep .{0,20}in mind))
opener	(great question|reaching out|getting in touch)
```
