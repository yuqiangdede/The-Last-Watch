"""Render an approved chapter cue sheet through the local ACE Music Flash studio."""
import argparse, json, re, time, uuid
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler
from urllib.error import HTTPError

p = argparse.ArgumentParser()
p.add_argument("plan", type=Path)
p.add_argument("--ace", type=Path, default=Path(r"D:\Code\PyCode\ACE\ACE-Music-V1-Flash"))
mode = p.add_mutually_exclusive_group()
mode.add_argument("--analysis", action="store_true")
mode.add_argument("--redo")
mode.add_argument("--resume", action="store_true")
a = p.parse_args()
root = a.plan.resolve().parent
def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))
def save(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
    tmp.replace(path)

d = read(a.plan)
cues = {}
notes = ["# " + d["chapter"], d["style"]]
table = ["# 配乐设计表","编号 | 原文起止 | 情节 | 情绪 | 风格 | 主奏 | 配器 | 目标调式 | 秒 | ACE 提示词","|".join(["---"]*10)]
for c in d["cues"]:
    k = c["id"]
    if not re.fullmatch(r"BGM\d{2,4}", k) or k in cues:
        p.error("编号无效或重复 "+k)
    for field in "title range plot emotion instruments caption".split():
        if not c[field].strip():
            p.error(k+" 缺少 "+field)
    t = c["duration"]
    if type(t)!=int or not 1<=t<=600 or len(c["caption"])>1980:
        p.error(k+" 时长或提示词长度无效")
    cues[k] = c
    notes.extend(["## "+k+" "+c["title"],c["range"],c["plot"],c["emotion"]])
    table.append(" | ".join(str(c.get(f,"未标注")).replace("|","／").replace("\n"," ") for f in "id range plot emotion genre lead instruments tonality duration caption".split()))
if not cues or (a.redo and a.redo not in cues):
    p.error("没有匹配段落")
for name, lines, sep in [("01_情节与情绪分析",notes,"\n\n"),("02_配乐设计表",table,"\n")]:
    (root/(name+".md")).write_text(sep.join(lines)+"\n", encoding="utf8")
if a.analysis:
    print("只分析",list(cues))
    quit()

import soundfile as sf
import numpy as np
out = root/"BGM"
out.mkdir(exist_ok=True)
ledger = root/"04_生成记录.json"
history = read(ledger) if ledger.exists() else []
addr = (a.ace/"data/address").read_text().strip()
if not re.fullmatch(r"127\.0\.0\.1:\d+",addr):
    p.error("需要本机 ACE 地址")
client = build_opener(ProxyHandler({}))
def call(path="/state", body=None):
    req = Request("http://"+addr+path, None if body is None else json.dumps(body).encode(),
                  {"Content-Type":"application/json"})
    try:
        with client.open(req,timeout=30) as r:
            return r.read() if path.startswith("/audio") else json.load(r)
    except HTTPError as e:
        raise RuntimeError(e.read().decode()[:400]) from e

def render(k,c):
    last = next((x for x in reversed(history) if x["id"]==k),None)
    if last and not a.redo:
        if last.get("file") and (out/last["file"]).is_file():
            if last["cue"]!=c:
                raise ValueError("设计已改变，请用 --redo "+k)
            print(k,"已有文件")
            return
        if not a.resume or last["cue"]!=c:
            raise ValueError("核对生成记录后使用 --resume 或 --redo "+k)
        rec = last
    else:
        until = time.monotonic()+600
        while True:
            state = call()
            if any(j["state"] not in ("完成","取消","失败") for j in state["jobs"]):
                raise ValueError("队列中有其他任务，未启动")
            if state["health"]=="模型就绪" and state["paused"]:
                break
            if time.monotonic()>until or state["health"]=="加载失败":
                raise TimeoutError(state["health"])
            time.sleep(3)
        tag = k+"-"+uuid.uuid4().hex[:10]
        item = dict(name=tag,mode="纯音乐",lyrics="",duration=c["duration"],count=1,
                    caption="Instrumental underscore, instruments only. "+c["caption"])
        rec = dict(id=k,cue=c,item=item,status="等待核对")
        history.append(rec)
        save(ledger,history)
        print("提交",tag,flush=True)
        call("/",dict(a="add",items=[item],start=True))
    until = time.monotonic()+3600
    while True:
        jobs = [j for j in call()["jobs"] if j["info"]["name"]==rec["item"]["name"]]
        if len(jobs)!=1:
            raise ValueError("未唯一匹配，请核对工作台")
        j = jobs[0]
        if j["state"]!=rec["status"]:
            rec.update(job=j["id"],status=j["state"],seed=j["info"].get("seed"))
            save(ledger,history)
        if j["state"]=="完成":
            break
        if j["state"] not in ("等待","生成") or time.monotonic()>until:
            raise RuntimeError(str(j.get("note"))+" "+j["state"])
        time.sleep(3)
    title = re.sub(r'[<>:"/\\|?*\x00-\x1f]',"_",c["title"])[:45]
    path = out/f"{k}_{title}_{j['id']}.flac"
    tmp = path.with_suffix(".part")
    tmp.write_bytes(call(f"/audio/{j['id']}.flac"))
    with sf.SoundFile(tmp) as f:
        seconds = f.frames/f.samplerate
        peak = max((float(np.abs(b).max()) for b in f.blocks(blocksize=65536)),default=0)
        if f.format!="FLAC" or peak<0.0001 or abs(seconds-c["duration"])>max(2,c["duration"]*.05):
            raise ValueError(f"音频需复核 {seconds}s peak={peak}")
    tmp.rename(path)
    rec.update(file=path.name,seconds=seconds,peak=peak,listening="人声及情绪待试听")
    rec.pop("error",None)
    save(ledger,history)
    print(path,seconds,peak,flush=True)

for k,c in cues.items():
    if a.redo and k!=a.redo:
        continue
    try:
        render(k,c)
    except Exception as e:
        if history and history[-1]["id"]==k and not history[-1].get("file"):
            history[-1]["error"]=str(e)
            save(ledger,history)
        raise SystemExit(f"{k}: {e}") from e
