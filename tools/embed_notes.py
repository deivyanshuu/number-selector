"""Copy notes-kb.md into naam-ank-studio.html, between <!--KB-START--> and <!--KB-END-->. Run from the project folder."""
A, B = "<!--KB-START-->", "<!--KB-END-->"
rd = lambda p: open(p, encoding="utf-8", newline="").read().replace("\r\n", "\n")
s, kb = rd("naam-ank-studio.html"), rd("notes-kb.md")
assert "</script" not in kb.lower() and s.count(A) == 1 and s.count(B) == 1
i, j = s.index(A) + len(A), s.index(B)
open("naam-ank-studio.html", "w", encoding="utf-8", newline="").write(s[:i] + "\n" + kb.strip("\n") + "\n" + s[j:])
print("embedded", kb.count("\n"), "lines of notes")
