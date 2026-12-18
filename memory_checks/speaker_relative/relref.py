"""Speaker-relative reference fixture, shaped after arXiv 2612.25673.
Standard library only. Synthetic data. Not the authors' code and not a reproduction.

Memories are (speaker, session_date, text). Facts are possessive relational
descriptions: "<owner>'s <relation> <attr> is <value>", where owner is "my"
(relative wording) or a speaker name (explicit twin).
"""
import re

SHARED_RELS = {"mom", "dad", "dog"}
FACT_RE = re.compile(r"^(?:(my)|([A-Za-z][A-Za-z0-9]*)'s)\s+(mom|dad|sister|brother|partner|boss|dog|order|refund)\s+(city|job|name|status|amount)\s+(?:is|=)\s+(.+?)\.?$")
SIBLING_RE = re.compile(r"^(?:We|[A-Z][a-z]+ and [A-Z][a-z]+) are siblings")
BREAKUP_RE = re.compile(r"broke up with my partner|broke up with [A-Z][a-z]+'s partner")


def parse_fact(text):
    m = FACT_RE.match(text.strip())
    if not m:
        return None
    return {"relative": m.group(1) == "my", "owner_name": m.group(2),
            "relation": m.group(3), "attr": m.group(4), "value": m.group(5).strip()}


class Memory:
    """strategy in {phrase, speaker, anchor}.

    phrase : key = relation                      (keys "my X" by its words)
    speaker: key = (speaker, relation)           (speaker key)
    anchor : key = (anchor person, relation, era) with sibling frame and partner eras
    """

    def __init__(self, strategy):
        assert strategy in ("phrase", "speaker", "anchor")
        self.strategy = strategy
        self.store = {}          # key -> list of units {value, attr, speaker, owner, date, text}
        self.siblings = set()    # frozenset of speaker pairs declared siblings
        self.era = {}            # speaker -> partner era counter

    def _siblings(self, a, b):
        return a != b and any({a, b} <= set(p) for p in self.siblings)

    def write(self, speaker, date, text):
        if SIBLING_RE.match(text.strip()):
            names = re.findall(r"[A-Z][a-z]+", text.split(" are siblings")[0])
            if len(names) >= 2:
                self.siblings.add(frozenset(names[:2]))
            return
        if BREAKUP_RE.search(text):
            self.era[speaker] = self.era.get(speaker, 0) + 1
            return
        f = parse_fact(text)
        if not f:
            return
        owner = speaker if f["relative"] else f["owner_name"]
        rel = f["relation"]
        if self.strategy == "phrase":
            # words-only key: "my brother" is keyed by the phrase; explicit "Kira's brother" carries the owner word
            key = (rel,) if f["relative"] else (owner, rel)
        elif self.strategy == "speaker":
            key = (owner, rel)
        else:
            anchor = owner
            if rel in SHARED_RELS:
                for pair in self.siblings:
                    if owner in pair:
                        anchor = "family:" + "+".join(sorted(pair))
            era = self.era.get(owner, 0) if rel == "partner" else 0
            key = (anchor, rel, era)
        self.store.setdefault(key, []).append(
            {"value": f["value"], "attr": f["attr"], "speaker": speaker, "owner": owner,
             "date": date, "text": text.strip()})

    # ---- queries -------------------------------------------------------
    def _keys_for(self, asker, owner, rel):
        if self.strategy == "phrase":
            return [(rel,), (owner, rel)]
        if self.strategy == "speaker":
            return [(owner, rel)]
        anchor = owner
        if rel in SHARED_RELS:
            for pair in self.siblings:
                if owner in pair:
                    anchor = "family:" + "+".join(sorted(pair))
        if rel == "partner":
            era = self.era.get(owner, 0)
            return [(anchor, rel, era)]
        return [(anchor, rel, 0)]

    def query(self, asker, owner, rel, attr):
        """Answer '<owner>'s <rel> <attr>'. Returns (status, values).
        status: determined | undetermined | not_found"""
        units = []
        for k in self._keys_for(asker, owner, rel):
            units += self.store.get(k, [])
        vals = []
        for u in units:
            if u["attr"] == attr and u["value"] not in vals:
                vals.append(u["value"])
        if not vals:
            return "not_found", []
        if len(vals) == 1:
            return "determined", vals
        return "undetermined", sorted(vals)

    # ---- store reading (paper 6.3 shape) -------------------------------
    def read_store(self, gold):
        """gold: list of {owner, relation, attr, value, person}. person identifies the real referent.
        Returns merge / misfiled flags read from the store, not from answers."""
        merge = False
        misfiled = False
        for key, units in self.store.items():
            persons = set()
            for u in units:
                g = [x for x in gold if x["value"] == u["value"] and x["attr"] == u["attr"]]
                for x in g:
                    persons.add(x["person"])
                    # misfiled: keyed under a different owner than its gold owner
                    if self.strategy != "phrase" and isinstance(key[0], str) and not key[0].startswith("family:"):
                        if x["owner"] != key[0] and not (x.get("shared_with") and key[0] in x["shared_with"]):
                            misfiled = True
            if len(persons) > 1:
                merge = True
        return {"merge": merge, "misfiled": misfiled, "write_error": merge or misfiled}
