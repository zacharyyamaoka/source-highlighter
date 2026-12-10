"""
01 · Make a Source
==================

A link, a file or text: every entry point gives the same frozen `Source`. A link costs no network until you
`.capture()` it; a file is read, hashed and its kind sniffed.
"""

from pathlib import Path

from source_highlighter import Source

FIXTURES = next(d / "tests/fixtures" for d in (Path.cwd(), *Path.cwd().parents) if (d / "tests/fixtures").is_dir())

link = Source.from_url("https://www.steadywin.cn/en/h-pd-9.html")  # a link: no network yet
print(link.kind, link.media_type, link.is_saved)

pdf = Source.from_file(FIXTURES / "j60-joint.pdf")  # read, hashed, kind sniffed
print(pdf.kind, pdf.media_type, pdf.id[:12])

note = Source.from_text("| Part | Rated torque |\n|---|---|\n| GIM4305-10 | 1 N·m |\n")
print(note.kind, note.media_type, note.text().splitlines()[2])

print(sorted(pdf.to_dict()))  # the contract §5 Reference source it round-trips to
