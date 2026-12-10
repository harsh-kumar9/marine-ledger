"""Replay the follow-up without writing to the frozen evidence."""
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def run(script):
    return subprocess.run([sys.executable, str(script)], check=True, capture_output=True).stdout


def verify():
    for folder,script,result in [
        ("stations","check.py","results.json"),("marking","check.py","results.json"),
        ("omissions","replay.py","results.json"),("omissions","catalog-check.py","catalog-check.json"),
        ("page-break","replay-source.py","provider-check.json"),("page-break","catalog-check.py","catalog-check.json"),
    ]:
        out = run(HERE/folder/script)
        assert json.loads(out) == json.loads((HERE/folder/result).read_bytes()), (folder,script)
    for folder in ("omissions","page-break"):
        for req in json.loads((HERE/folder/"catalog-requests.json").read_bytes())["requests"]:
            assert hashlib.sha256((HERE/folder/req["file"]).read_bytes()).hexdigest() == req["sha256"]
    # These upstream scripts materialize results next to their inputs. Use disposable copies
    # and retain the original relative layout for their links to the shared evidence.
    with tempfile.TemporaryDirectory() as tmp:
        exp = Path(tmp)/"experiments/pola-audit"
        copy = exp/"followup"
        copy.mkdir(parents=True)
        (Path(tmp)/"data").symlink_to(HERE.parents[2]/"data",target_is_directory=True)
        (exp/"sources").symlink_to(HERE.parent/"sources",target_is_directory=True)
        for name,scripts,outputs in [
                ("authority",("audit.py",),("ledger.json","results.json")),
                ("survey",("analyze.py","medits.py"),("results.json","medits-results.json"))]:
            shutil.copytree(HERE/name,copy/name)
            for target in outputs:
                (copy/name/target).unlink()
            for script in scripts:
                run(copy/name/script)
            for target in outputs:
                assert (copy/name/target).read_bytes() == (HERE/name/target).read_bytes(), (name,target)
    folder = HERE/"archives"
    sources = json.loads((folder/"sources.json").read_bytes())
    assert hashlib.sha256((folder/"siboga-haingsisi-extract.pdf").read_bytes()).hexdigest() == sources["siboga"]["extract_sha256"]
    assert hashlib.sha256((folder/"gbif-vienna-abra.json").read_bytes()).hexdigest() == sources["gbif_vienna"]["sha256"]
    assert hashlib.sha256((folder/sources["vienna_inventory"]["extract"]).read_bytes()).hexdigest() == sources["vienna_inventory"]["extract_sha256"]
    assert hashlib.sha256((folder/"siboga-log-4029.xml").read_bytes()).hexdigest() == sources["ship_journal"]["item_xml_sha256"]
    for term, record in sources["divina"]["responses"].items():
        raw = gzip.decompress((folder/f"divina-{term or 'all'}.html.gz").read_bytes())
        assert hashlib.sha256(raw).hexdigest() == record["html_sha256"]
    print("Replayed the follow-up ledgers and checked the frozen catalog and collection evidence.")


if __name__ == "__main__":
    verify()
