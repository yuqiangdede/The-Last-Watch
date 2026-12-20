from pathlib import Path
import json,html,hashlib
import soundfile as sf
P=Path(__file__).resolve().parents[1]
def read(f): return json.loads(f.read_text(encoding='utf-8-sig'))
def write(f,x): (P/f).write_text(x,encoding='utf8')
head="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>崖边戍卒 · 谁来接班</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1050px;background:#101b23;color:#f2e8d4;font:17px/1.85 system-ui;padding:5vw 5vw 12vh}h1,h2{font-family:STSong,SimSun,serif;line-height:1.25}h1{font-size:clamp(35px,6vw,63px);margin:.35em 0}h2{font-size:32px;margin:12px 0}small,b,summary{color:#eabc76;letter-spacing:.06em}a{color:#9dd4cf;text-decoration:none}nav{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:6px;margin:32px 0}nav a{background:#1c303b;padding:8px 16px}nav a:hover,article:target{background:#223742}article{padding:30px 4%;border-top:1px solid #42606d}audio{width:100%;margin:16px 0 0}details{margin-top:14px;color:#c2d2d4}summary{cursor:pointer}p{margin:10px 0}footer{margin-top:24px;color:#aac0c6}</style>
<small>崖 边 戍 卒　／　十二场配乐</small><h1 id="top">谁来接班</h1><p>从七折岩的半盏热水，到栖原门口的一盏灯。</p>
<small>全书剧透　·　独立 FLAC　·　下列调式与配器为设计目标</small>"""
spots=[
(32,'霍山摊手比饼',55,'骂风的笑话'),
(16,'看见胳膊',59,'听坡下喊小年'),
(7,'第一次叫乔木',21,'头一声我听见了'),
(19,'船落稳后听第三下',48,'舱口再响'),
(29,'医师说出终判',46,'她怎么知道'),
(33,'争哪只脚露在外面',68,'冷么'),
(36,'石望应声',69,'收回追兵'),
(22,'湿鞋贴上来',42,'姨今晚住哪儿'),
(6,'凭什么限制我',82,'师傅从没听过'),
(32,'两只靴子',62,'催后船靠岸'),
(15,'确认时辰',43,'水碗碰手'),
(32,'留下一只碗',80,'窗栓松动')]
nav=[];cards=[];md=['# 《崖边戍卒》谁来接班 · 十二场配乐','','打开 [离线试听](试听.html)，点曲名后按播放。切换播放时前一首自动暂停。含全书结局。','','[全书情绪与铺垫](01_全书情绪与铺垫.md)　[配乐总表](02_配乐总表.md)　[试听记录](03_试听记录.md)　[REAPER 工程](谁来接班.rpp)','','|曲目与原始 FLAC|正文|实长（秒）|任务 / 种子|参数|','|---|---|---:|---|---|']
rpp=['<REAPER_PROJECT 0.1 "7.0" 0','  RIPPLE 0','  TEMPO 120 4 4','  TIMEMODE 1 5 -1 30 0 0 -1','  SAMPLERATE 48000 0 0']
tracks=[];pos=0;total=0;checks=[];lst=['#EXTM3U']
plans=sorted(P.glob('BGM*/03_生成参数.json'))
assert len(plans)==12
for i,f in enumerate(plans,1):
 d=f.parent;plan=read(f);c=plan['cues'][0];k=c['id'];title=c['title'];ch=plan['chapter']
 h=read(d/'04_生成记录.json')[-1]
 assert h['cue']==c and h.get('file') and h['status']=='完成'
 audio=d/'BGM'/h['file'];path=audio.relative_to(P).as_posix()
 info=sf.info(audio);t=info.frames/info.samplerate;total+=t
 assert abs(t-h['seconds'])<.001
 checks.append(hashlib.sha256(audio.read_bytes()).hexdigest()+'  '+path)
 lst.extend([f'#EXTINF:{round(t)},{k} {title}',path])
 nav.append(f'<a href="#{k}"><small>{i:02}</small>　{title}</a>')
 cards.append(f"""<article id="{k}"><small>{k}　/　{ch}　·　{t:.2f} 秒</small><h2>{title}</h2>
 <p>{c['thought']}</p><audio controls preload="none" src="{path}"></audio>
 <details><summary>铺垫、氛围与进出点</summary><p>{c['setup']}</p><p>{c['atmosphere']}</p><p>{c['range']}</p>
 <b>{c['tonality']}　·　{c['bpm']} BPM　·　{c['instruments']}</b><p>{c['direction']}</p><a href="{path}">原始 FLAC</a>　<a href="#top">回到曲目</a></details></article>""")
 md.append(f"|[{k} {title}]({path})|{ch}|{t:.2f}|{h['job']} / {h['seed']}|[JSON]({f.relative_to(P).as_posix()})|")
 rpp.append(f'  MARKER {i} {pos:.6f} "{k} {title}" 0 0 1 B')
 a,x,b,y=spots[i-1]
 for j,sec,label in [(1,a,x),(2,b,y)]:
  rpp.append(f'  MARKER {10+i*2+j} {pos+sec:.6f} "{k} {label}" 0 0 1 B')
 cards[-1]=cards[-1].replace('<p>'+c['range'],f'<p>建议对点　{a} 秒 · {x}　／　{b} 秒 · {y}</p><p>'+c['range'])
 tracks.append(f"""  <TRACK
    NAME "{k} {title}"
    VOLPAN 1 0 -1 -1 1
    <ITEM
      POSITION {pos:.6f}
      LENGTH {t:.9f}
      LOOP 0
      FADEIN 1 0.06 0 1 0 0 0
      FADEOUT 1 {7 if i==8 else 3 if i in (2,5,6,8,9,11,12) else 1.5} 0 1 0 0 0
      NAME "{ch}"
      VOLPAN 1 0 1 -1
      SOFFS 0
      PLAYRATE 1 1 0 -1 0 0.0025
      <SOURCE FLAC
        FILE "{path}"
      >
    >
  >""")
 pos+=t+3
write('谁来接班.rpp','\n'.join(rpp+tracks+['>','']))
write('试听.html',head+'<nav>'+''.join(nav)+'</nav>'+''.join(cards)+"""<footer>原始生成版 · 未混入人声旁白。REAPER 内另设可调尾淡出。</footer><script>document.addEventListener('play',e=>document.querySelectorAll('audio').forEach(a=>{if(a!==e.target)a.pause()}),true)</script></html>""")
write('原声.m3u8','\n'.join(lst)+'\n')
write('SHA256.txt','\n'.join(checks)+'\n')
md.append(f"""
原声合计 **{int(total//60)} 分 {total%60:.2f} 秒**。[本地播放列表](原声.m3u8)按卷序排列。移动时保留整个文件夹。SHA256.txt 用于比对音频。

## 剪辑与重做

- 每场独立一轨，按故事顺序错开，曲间留 3 秒。REAPER 的 1–12 号标记定位各场起点。另有 24 个动作标记，均为建议对点，试听页可查各曲内秒数。普通曲尾淡出 1.5 秒，较静的段落 3 秒，《两扇门》7 秒。原始 FLAC 不变。项目时间尺仅供选曲，素材以原速播放，未贴合真人朗读。按总表的动作点移动或裁短，先避开关键台词。每首是立体声成品，无法单独调节每件乐器。
- 各曲目录保留情节、设计表、生成参数及工作台记录。04 文件的 listening 是生成时的初始状态，实际抽听见独立试听记录。原始参数不要覆盖。重做时复制对应的 03 文件到新目录，编辑后运行下方命令。工作台须已就绪、没有其他待处理任务，使用本机 ACE-Music-V1-Flash。重新生成会产生新种子，不能保证原样复现。
- 在工程目录启动 PowerShell，把 $plan 指到新目录的参数文件，按实际曲号替换 BGM01。脚本副本来自本机 novel-to-bgm。scripts/build.py 只在需要从十二个原目录重新整理索引时使用，会重写试听页、列表、README、校验表和 RPP，手工剪辑请另存副本。

~~~powershell
$ace = 'D:\\Code\\PyCode\\ACE\\ACE-Music-V1-Flash'
$plan = '新目录\\03_生成参数.json'
& "$ace\\runtime\\python.exe" -X utf8 .\\scripts\\score.py $plan --ace $ace --redo BGM01
~~~
""")
write('README.md','\n'.join(md))
print(total)
