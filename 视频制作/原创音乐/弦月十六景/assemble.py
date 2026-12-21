from pathlib import Path
import subprocess as sp,json,time,sys,hashlib
tl=json.loads(Path('时间线.json').read_text('utf8'))
mp4=Path('弦月十六景.mp4')
lines=[';FFMETADATA1','title=弦月十六景 · 谁来接班','album=崖边戍卒','comment=十六首原声配乐 · 抽象音乐影像']
playlist=[];sub=[]
def stamp(t):
 t=round(t*1000)
 return '%02d:%02d:%02d,%03d'%(t//3600000,t//60000%60,t//1000%60,t%1000)
for i,a in enumerate(tl):
 path=Path('work/%02d.mp4'%i)
 while not path.exists():
  if '--wait' not in sys.argv:raise FileNotFoundError(path)
  time.sleep(2)
 info=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',path]))['streams'][0]
 assert int(info['nb_frames'])==a['end']-a['start']
 assert hashlib.sha256((Path('../十二场试听站/dist')/a['file']).read_bytes()).hexdigest()==a['sha256']
 playlist+=["file '%02d.mp4'"%i,'duration %.9f'%((a['end']-a['start'])/24)]
 lines.extend(['[CHAPTER]','TIMEBASE=1/24','START='+str(a['start']),'END='+str(a['end']),'title=%02d · %s'%(i+1,a['title'])])
 sub.append('%d\n%s --> %s\n%s\n'%(i+1,stamp(a['start']/24+.35),stamp(a['start']/24+6.9),a['title']))
Path('work/cuts.txt').write_text('\n'.join(playlist)+'\n','utf8')
Path('work/meta.txt').write_text('\n'.join(lines)+'\n','utf8')
Path('曲名.srt').write_text('\n'.join(sub),'utf8')
print('muxing',flush=True)
sp.run('ffmpeg -y -hide_banner -loglevel error -f concat -safe 0 -i work/cuts.txt -f f32le -ar 48000 -ac 2 -i work/audio.f32 -i work/meta.txt -map 0:v -map 1:a -map_metadata 2 -map_chapters 2 -c:v copy -c:a aac -b:a 320k -movflags +faststart'.split()+[mp4],check=True)
print(mp4,mp4.stat().st_size,flush=True)
info=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams','-show_chapters',mp4]))
assert len(info['chapters'])==16
assert int(info['streams'][0]['nb_frames'])==tl[-1]['end']
assert abs(float(info['streams'][0]['duration'])-float(info['streams'][1]['duration']))<.045
for a,c in zip(tl,info['chapters']):
 assert a['title'] in c['tags']['title'] and abs(float(c['start_time'])-a['start']/24)<.01
print('timeline checked',flush=True)