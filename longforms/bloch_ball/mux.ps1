$ErrorActionPreference="Stop"
$audio="$HOME\OneDrive\Desktop\manim_video\exports\블로흐_구.mp3"
ffmpeg -v error -y -f concat -safe 0 -i parts.txt -i $audio -i bloch.srt -map 0:v -map 1:a -map 2:s -c:v copy -c:a aac -b:a 256k -c:s mov_text -metadata:s:s:0 language=kor -metadata:s:a:0 language=kor -disposition:s:0 0 -movflags +faststart bloch.mp4
if($LASTEXITCODE){throw 'mux'}
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,start_time,duration,nb_frames bloch.mp4
ffmpeg -v error -xerror -i bloch.mp4 -map 0:v -map 0:a -f null -
if($LASTEXITCODE){throw 'decode'}
