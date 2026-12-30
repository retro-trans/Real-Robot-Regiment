"""Transcribe movie audio locally. py -3.11 tools/transcribe.py MODEL OUT.json"""
import sys,json,glob,os
os.environ['HF_HUB_OFFLINE']='1'
import site,ctypes
for d in site.getsitepackages():
    for x in sorted(glob.glob(d+'/nvidia/*/bin/*.dll')):
        os.environ['PATH']=os.path.dirname(x)+';'+os.environ['PATH']
        try: ctypes.WinDLL(x)
        except OSError as e: print(e)
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[1],device='cuda',compute_type='int8_float16')
out={}
for f in sorted(glob.glob('work/source/mov/*.wav')):
    n=os.path.basename(f)[:-4]
    s,_=m.transcribe(f,language='ja',beam_size=5,vad_filter=False,word_timestamps=True,condition_on_previous_text=False,initial_prompt=os.environ.get('PROMPT') or None,hallucination_silence_threshold=1.0)
    out[n]=[(round(x.start,2),round(x.end,2),round(x.avg_logprob,2),round(x.no_speech_prob,2),x.text) for x in s]
    print(n);[print('  ',*r) for r in out[n]]
json.dump(out,open(sys.argv[2],'w',encoding='utf8'),ensure_ascii=False,indent=0)
