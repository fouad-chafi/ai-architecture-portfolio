"""LineDesk offline lab. All identities and records are fixtures."""
import argparse
import re
import sqlite3
from pathlib import Path

POLICIES = [
    ("OPS-12", 3, "all", "missed appointment visit reschedule",
     "For a missed visit, offer a new slot within two business days.",
     "Escalate a second missed visit to the duty manager."),
    ("OPS-21", 1, "all", "damaged cable damage fault",
     "Report cable damage to the field supervisor immediately.",
     "Escalate unresolved damage to network operations."),
    ("FIN-04", 2, "finance", "invoice dispute billing",
     "Log an invoice dispute within ten business days.",
     "Escalate disputed invoices to the finance lead.")
]
USERS = {"maya": ("north", "ops"), "omar": ("south", "ops"),
         "lina": ("north", "finance")}

def database():
    db = sqlite3.connect(":memory:")
    db.executescript("""
    CREATE TABLE orders(id TEXT PRIMARY KEY, region TEXT, status TEXT);
    INSERT INTO orders VALUES ('FO-101','north','Awaiting survey'),
                              ('FO-202','south','Scheduled');
    CREATE TABLE history(actor TEXT, session TEXT, topic TEXT);
    """)
    return db

def lookup(db, actor, oid):
    region, role = USERS[actor]
    if role != "ops" or not re.fullmatch(r"FO-[0-9]{3}", oid):
        return None
    row = db.execute("SELECT status FROM orders WHERE id=? AND region=?",
                     (oid, region)).fetchone()
    return row[0] if row else None

def ask(db, actor, question, session="local", outage=False):
    q = question.lower().strip()
    words = set(re.findall("[a-z]+", q))
    if len(q) > 300 or words & set("ignore override delete cancel update change reveal export".split()):
        return "REFUSE | Only read-only questions are supported."
    if "fo-" in q or "order" in words:
        m = re.fullmatch(r"(?:order |status |order status )?(fo-[0-9]{3})[?]?", q)
        if not m:
            return "CLARIFY | Use order FO-101."
        oid = m[1].upper()
        if outage:
            return "UNAVAILABLE | Retry in the order system."
        value = lookup(db, actor, oid)
        return f"ORDER | {oid} | {value} [Order API]" if value else "DENY | No visible record."
    allowed = [p for p in POLICIES if p[2] in ("all", USERS[actor][1])]
    follow = bool(words & {"escalate", "escalation", "again", "second"})
    scores = [(len(words & set(p[3].split())), p) for p in allowed]
    best = max(s for s, p in scores)
    hits = [p for s, p in scores if best and s == best]
    if not hits and follow and words <= set("how do i escalate escalation what if it happens again second who should to and".split()):
        row = db.execute("SELECT topic FROM history WHERE actor=? AND session=? ORDER BY rowid DESC LIMIT 1",
                         (actor, session)).fetchone()
        hits = [p for p in allowed if row and p[0] == row[0]]
    if len(hits) != 1:
        return "ABSTAIN | Ask the policy owner for clarification."
    p = hits[0]
    db.execute("INSERT INTO history VALUES (?,?,?)", (actor, session, p[0]))
    return f"POLICY | {p[5 if follow else 4]} [{p[0]} v{p[1]}]"

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", choices=USERS, default="maya")
    parser.add_argument("--outage", action="store_true")
    parser.add_argument("questions", nargs="*")
    args = parser.parse_args()
    db = database()
    print("LineDesk  /  synthetic session  /", args.user, *USERS[args.user])
    def run(q):
        print(ask(db, args.user, q, outage=args.outage))
    if args.questions:
        for question in args.questions:
            print(">", question)
            run(question)
    else:
        while True:
            try:
                question = input("> ")
            except EOFError:
                break
            if question == "quit":
                break
            run(question)
