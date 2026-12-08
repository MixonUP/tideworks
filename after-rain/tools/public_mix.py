import json,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
audio=root/'audio'
ff=['ffmpeg','-hide_banner','-loglevel','error','-y']
target='I=-16:LRA=12:TP=-1.8'
def run(args):return subprocess.run(args,capture_output=True,check=True)
def write_piano_mix():
    inputs=['-i',str(audio/'Glassworks_Nocturne.wav'),'-i',str(audio/'Harbour_Foley.wav')]
    filt='[0:a][1:a]amix=inputs=2:duration=first:normalize=0'
    res=run(['ffmpeg','-hide_banner','-nostats','-y',*inputs,'-filter_complex',filt+',loudnorm='+target+':print_format=json','-f','null','-']).stderr.decode()
    data=json.loads(res[res.rfind('{'):res.rfind('}')+1])
    keys=dict(measured_I='input_i',measured_TP='input_tp',measured_LRA='input_lra',measured_thresh='input_thresh',offset='target_offset')
    measured=':'.join(k+'='+data[v] for k,v in keys.items())
    run(ff+inputs+['-filter_complex',filt+',loudnorm='+target+':'+measured+':linear=true,aresample=48000','-c:a','pcm_s24le','-t','60',str(audio/'Glassworks_Public_Mix.wav')])
if __name__=='__main__':write_piano_mix()
