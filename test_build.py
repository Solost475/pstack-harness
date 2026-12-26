"""Contract and fault-injection checks. No upstream test or installer is run."""
from pathlib import Path
import sys
import json
from build import ROOT, HOSTS, tree, catalog, adapt, validate, check

repo = Path(sys.argv[1])
_,src = tree(repo,"HEAD:pstack")
names = catalog(src)
version = json.loads(src["plugin.json"][0])["version"]
for host in HOSTS:
    files=adapt(src,names,host,version)
    validate(src,{host:files},names)
    for bad in ("skills/poteto-mode/ORIGINAL.md", "skills/poteto-mode/playbooks/bug-fix.md",
                "skills/poteto-mode/references/HOST.md","skills/arena/SKILL.md"):
        broken=files.copy()
        del broken[bad]
        try:
            validate(src,{host:broken},names)
        except (ValueError, KeyError):
            continue
        raise RuntimeError(host+" failed to detect missing "+bad)
    print(host,"coverage and four broken package checks passed")
for manifest,expected in [(".agents/plugins/marketplace.json","./plugins/codex"),
                          (".claude-plugin/marketplace.json","./plugins/claude-code")]:
    data=json.loads((ROOT/manifest).read_bytes())
    plugin=data["plugins"][0]
    source=plugin["source"]
    check((source if isinstance(source,str) else source["path"])==expected and plugin["name"]=="pstack",manifest)
