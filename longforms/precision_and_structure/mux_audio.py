"""Attach the supplied MP3 in full; retain the rendered H.264 video packets."""
import argparse,hashlib,json,shutil,subprocess
from pathlib import Path
import numpy as np

R=Path(__file__).resolve().parent;W=R.parents[1]
VIDEO=W/'exports/precision_and_structure_591s_animated_captioned.mp4'
AUDIO=W/'exports/정밀도.mp3'
OUTPUT=W/'exports/precision_and_structure_591s_with_audio.mp4'

def probe(path):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',str(path)]))

def packet_hash(path):
 return subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(path),'-map','0:v:0','-c','copy','-f','hash','-hash','sha256','-'],text=True).strip()

def start_pcm(path):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(path),'-t','8','-map','0:a:0','-ac','1','-ar','16000','-f','f32le','-']),dtype=np.float32).astype(np.float64)

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--verify-only',action='store_true');args=parser.parse_args()
 if not args.verify_only:
  subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(VIDEO),'-i',str(AUDIO),'-map','0:v:0','-map','1:a:0','-map_metadata','0','-map_chapters','0','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(OUTPUT)],check=True)
 data=probe(OUTPUT);video=next(s for s in data['streams'] if s['codec_type']=='video');audio=next(s for s in data['streams'] if s['codec_type']=='audio')
 assert (video['width'],video['height'],video['avg_frame_rate'],int(video['nb_frames']))==(1920,1080,'30/1',17730)
 assert len(data['chapters'])==10 and float(video['duration'])==591
 original_audio=probe(AUDIO);source_duration=float(original_audio['format']['duration'])
 assert abs(float(audio['duration'])-source_duration)<.05
 assert float(audio.get('start_time',0))==0 and float(video.get('start_time',0))==0
 original_hash=packet_hash(VIDEO);muxed_hash=packet_hash(OUTPUT);assert original_hash==muxed_hash
 source_pcm=start_pcm(AUDIO);muxed_pcm=start_pcm(OUTPUT);n=min(len(source_pcm),len(muxed_pcm))
 correlation=float(np.dot(source_pcm[:n],muxed_pcm[:n])/np.sqrt(np.dot(source_pcm[:n],source_pcm[:n])*np.dot(muxed_pcm[:n],muxed_pcm[:n])))
 assert correlation>.98,correlation
 shutil.copyfile(R/'captions.srt',OUTPUT.with_suffix('.srt'))
 report=dict(output=str(OUTPUT),source_video=str(VIDEO),source_audio=str(AUDIO),source_audio_sha256=hashlib.sha256(AUDIO.read_bytes()).hexdigest(),format_duration=float(data['format']['duration']),video_duration=float(video['duration']),audio_duration=float(audio['duration']),audio_source_duration=source_duration,video_packet_sha256=original_hash,start_waveform_correlation=correlation,video_frames=17730,chapters=10,video_codec=video['codec_name'],audio_codec=audio['codec_name'],audio_sample_rate=audio['sample_rate'],audio_channels=audio['channels'],narration_preserved_in_full=True)
 (R/'verification_with_audio.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(report,ensure_ascii=False),flush=True)

if __name__=='__main__':main()
