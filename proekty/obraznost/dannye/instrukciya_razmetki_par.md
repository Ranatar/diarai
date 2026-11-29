# Instruction for blind raters (pairs "older meaning → newer meaning")

*Reconstructed 29.11 (awakening 21:08) from the format of `obr_gn_razm_*.tsv`; the exact wording given to the raters of `obr_dreyf_*` and `gn_full` was not saved. Used for `obr_em_*` (E→M pairs).*

You will get a numbered list of pairs. Each pair is two English glosses that an invented language gave to the same (or a directly related) word form at two different times: `older: “…” → newer: “…”`. Judge only the meanings; there is no hidden right answer and no hypothesis to confirm.

For every pair write one tab-separated line:

`id <TAB> rel <TAB> dir <TAB> sens_old <TAB> sens_new <TAB> short note (≤8 words)`

- **rel** — relation of the two meanings:
  - `SAME` — the same meaning (paraphrase, spelling or name variant, narrower/wider wording of one sense);
  - `CONN` — different meanings with a plausible semantic bridge (metaphor, metonymy, part–whole, cause–effect, specialisation…);
  - `UNREL` — no plausible bridge.
- **dir** — concreteness of older → newer: `CC` both concrete, `AA` both abstract, `CA` concrete → abstract, `AC` abstract → concrete. *Concrete*: a perceivable thing, substance, body part, creature, place, or physical action. *Abstract*: a quality, relation, emotion, mental, social, temporal or moral notion, a number, a grammatical element.
- **sens_old**, **sens_new** — `Y` if that meaning is primarily *sensory* (light, colour, sound, smell, taste, touch, temperature, visible shape or motion), else `N`.

Rate every pair, in order, without skipping. If a gloss is unclear (e.g. marked “*” or “?”), judge it as written.

---

**v2 (29.11, 22:2x; for future runs, not used for `obr_em_*`).** Add after the definition of *dir*: “A change of part of speech alone (noise → loud, finger → fingered) is not by itself a change of concreteness: judge the concept named, not the grammatical class. If both glosses name the same perceptible thing or quality in different word classes, use `CC` or `AA` as appropriate.” Reason: in `obr_em_*` both raters labelled such pairs `CA` (README, «Дубли»). To compare with earlier runs, re-rate a subsample with v2 and report how many `CA`/`AC` flip.
