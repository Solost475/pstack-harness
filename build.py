"""Build only from Git blobs. Never evaluate a fetched workflow, hook or build script."""
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
import yaml

ROOT = Path(__file__).resolve().parent
SOURCE = "https://github.com/cursor/plugins"
HOSTS = ("codex", "antigravity", "deepseek")
CLAUDE = "harness/pstack/claude-code"
PIN = "skills/poteto-mode/"
LICENSE = "LICENSE"
def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def git(repo, *args, data=None):
    return subprocess.run(["git", "-C", str(repo), *args], input=data, stdout=subprocess.PIPE,
                          check=True, timeout=180).stdout

def tree(repo, rev):
    oid = git(repo,"rev-parse",rev).decode().strip()
    rows, seen = [], set()
    for r in git(repo,"ls-tree","-rz",oid).split(b"\0"):
        if not r:
            continue
        meta, name = r.decode().split("\t",1)
        mode, kind, blob = meta.split()
        check(mode in ("100644","100755") and kind=="blob", name)
        check(not re.search(r'[\\:*?"<>|\x00-\x1f]',name) and name.casefold() not in seen, name)
        for part in name.split("/"):
            check(part and part==part.rstrip(" .") and part.lower() not in
                  {".git",".github",".gitmodules",".gitattributes"}, name)
        seen.add(name.casefold())
        rows.append((name,int(mode,8),blob))
    payload=git(repo,"cat-file","--batch",data="".join(x[2]+"\n" for x in rows).encode())
    i=0
    files={}
    for name,mode,blob in rows:
        header=payload.index(b"\n",i)
        sha,kind,size=payload[i:header].decode().split()
        i=header+1
        buf=payload[i:i+int(size)]
        check((sha,kind)==(blob,"blob") and
              hashlib.sha1(b"blob %d\0"%len(buf)+buf).hexdigest()==blob, name)
        files[name]=(buf,mode)
        i+=len(buf)+1
    return oid,files

def entry(s):
    head=s[0].decode().split("---",2)
    check(len(head)==3 and not head[0],"invalid frontmatter")
    return yaml.safe_load(head[1])

def catalog(files):
    names={}
    for path,blob in files.items():
        if path.startswith("skills/") and path.endswith("/SKILL.md") and path.count("/")==2:
            name=path.split("/")[1]
            meta=entry(blob)
            check(re.fullmatch("[a-z0-9-]{1,64}",name) and meta["name"]==name and
                  isinstance(meta["description"],str) and meta["description"].strip(),path)
            names[name]=meta
    return names

def playbooks(files):
    return sorted(x.split("/")[-1][:-3] for x in files if x.startswith(PIN+"playbooks/") and x.endswith(".md"))

def file(text):
    return text.encode("utf-8"),0o100644

def encode(data):
    return json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+"\n"

def adapt(source, names, host, version):
    out={k:v for k,v in source.items() if k.startswith(("skills/","docs/","agents/","assets/")) or k in {LICENSE,"README.md"}}
    guide=PIN+"references/HOST.md"
    check(guide not in out,guide)
    out[guide]=file("\n".join((ROOT/"adapters"/(x+".md")).read_text("utf-8") for x in ("common",host)))
    for name,meta in names.items():
        path=f"skills/{name}/"
        src=path+"ORIGINAL.md"
        check(src not in out,src)
        out[src]=out.pop(path+"SKILL.md")
        fm={"name":name,"description":meta["description"]}
        if name=="setup-pstack":
            fm["description"]="Check pstack session model options on this host. Do not write Cursor settings."
        if host=="codex" and meta.get("disable-model-invocation"):
            key=path+"agents/openai.yaml"
            check(key not in out,key)
            out[key]=file("policy:\n  allow_implicit_invocation: false\n")
        elif meta.get("disable-model-invocation"):
            fm["disable-model-invocation"]=True
        rel="references/HOST.md" if name=="poteto-mode" else "../poteto-mode/references/HOST.md"
        header="".join(k+": "+json.dumps(v,ensure_ascii=False)+"\n" for k,v in fm.items())
        body=(f"# pstack · {host} · {name}\n\n"
              f"先读取[宿主约定]({rel})，再读取[原文](ORIGINAL.md)。"
              "将原文中的 Cursor 专属调用按宿主约定映射，嵌套技能同样适用。"
              "路径均相对于本文件。原文与宿主权限不一致时以实际授权为准。\n")
        out[path+"SKILL.md"]=file("---\n"+header+"---\n\n"+body)
    manifest={"name":"pstack","version":version,"description":f"pstack for {host} · independent host mapping","license":"MIT"}
    if host=="codex":
        manifest["skills"]="./skills/"
        out[".codex-plugin/plugin.json"]=file(encode(manifest))
    if host=="antigravity":
        manifest["displayName"]="pstack"
        out["plugin.json"]=file(encode(manifest))
    if host=="deepseek":
        out["skills/poteto-mode/references/UPSTREAM-LICENSE"]=source[LICENSE]
    return out

def validate(source,packages,names):
    import posixpath
    for host,files in packages.items():
        check(set(catalog(files))==set(names) and playbooks(files)==playbooks(source),host+" coverage")
        check(files[LICENSE]==source[LICENSE],host+" license")
        if host not in HOSTS:
            continue
        for name,meta in names.items():
            p="skills/"+name+"/"
            check(files[p+"ORIGINAL.md"]==source[p+"SKILL.md"],host+" "+name)
            for link in re.findall(r"\]\((.*?)\)",files[p+"SKILL.md"][0].decode()):
                check(posixpath.normpath(p+link) in files,link)
            if host=="codex" and meta.get("disable-model-invocation"):
                check(yaml.safe_load(files[p+"agents/openai.yaml"][0])["policy"]["allow_implicit_invocation"] is False,name)
        for path,content in source.items():
            if path.startswith(("agents/","docs/","skills/")) and not (path.endswith("/SKILL.md") and path.count("/")==2):
                check(files[path]==content,path)

def export(dst,archive,files):
    with zipfile.ZipFile(archive,"w") as z:
        for path,(buf,mode) in sorted(files.items()):
            dest=dst/path
            dest.parent.mkdir(parents=True,exist_ok=True)
            with dest.open("xb") as f:
                f.write(buf)
            dest.chmod(mode&0o777)
            info=zipfile.ZipInfo("pstack/"+path)
            info.create_system=3
            info.external_attr=mode<<16
            z.writestr(info,buf,compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(archive) as z:
        check(len(z.namelist())==len(files) and not z.testzip(),archive)
        for path,(buf,mode) in files.items():
            check(z.read("pstack/"+path)==buf and z.getinfo("pstack/"+path).external_attr>>16==mode,path)

def main(repo,output):
    head=git(repo,"rev-parse","HEAD").decode().strip()
    oid,src=tree(repo,head+":pstack")
    coid,cl=tree(repo,head+":"+CLAUDE)
    version=json.loads(src["plugin.json"][0])["version"]
    check(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+",version),version)
    check(json.loads(cl[".claude-plugin/plugin.json"][0])["version"]==version,"Claude version mismatch")
    names=catalog(src)
    check({"poteto-mode","swarm","setup-pstack","arena","interrogate"}<=names.keys(),"missing core skills")
    check("bug-fix" in playbooks(src) and "docs/harness/claude-code.md" in cl,"layout mismatch")
    packages={"original":src,"claude-code":cl}
    for host in HOSTS:
        packages[host]=adapt(src,names,host,version)
    validate(src,packages,names)
    hashes={}
    assets=output/".release"
    assets.mkdir(parents=True,exist_ok=True)
    for host,files in packages.items():
        archive=assets/("pstack-"+host+".zip")
        dest=output/("upstream/pstack" if host=="original" else "plugins/"+host)
        export(dest,archive,files)
        hashes[archive.name]=hashlib.sha256(archive.read_bytes()).hexdigest()
    # Use Git blob content and modes, independent of zlib versions and file timestamps.
    digest=hashlib.sha256()
    for host,files in sorted(packages.items()):
        for path,(buf,mode) in sorted(files.items()):
            digest.update(f"{host}/{path}\0{mode}\0".encode()+hashlib.sha256(buf).digest())
    tag="pstack-"+version+"-"+digest.hexdigest()[:12]
    record=dict(tag=tag,source=SOURCE,version=version,upstream_tree=oid,claude_tree=coid,
                skills=sorted(names),playbooks=playbooks(src),files={h:len(f) for h,f in packages.items()})
    previous=ROOT/"sync.json"
    if previous.exists():
        old=json.loads(previous.read_bytes())
        for key in ("skills","playbooks"):
            removed=sorted(set(old[key])-set(record[key]))
            check(not removed,f"Review upstream removals before publishing: {removed}")
        if old["upstream_tree"]==oid and old["claude_tree"]==coid:
            head=old["source_commit"]
    record["source_commit"]=head
    (output/"sync.json").write_bytes(encode(record).encode())
    (assets/"sync.json").write_bytes((output/"sync.json").read_bytes())
    hashes["sync.json"]=hashlib.sha256((assets/"sync.json").read_bytes()).hexdigest()
    (assets/"SHA256SUMS").write_bytes("".join(f"{h}  {n}\n" for n,h in sorted(hashes.items())).encode())
    print(tag,head,len(names),"skills",len(playbooks(src)),"playbooks",record["files"])

if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
