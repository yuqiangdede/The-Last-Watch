import subprocess as sp,sys
def run(*args):sp.run(args,check=True)
run(sys.executable,'motion.py')
run(sys.executable,'score.py')
run('ffmpeg','-y','-v','error','-i','picture.mp4','-i','music.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-17:TP=-2:LRA=10','-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart','film-music.mp4')
