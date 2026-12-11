"""Lossless post-render tag correction for this reel's FFmpeg9 frame metadata.

Picture/audio packets are copied. An untouched original is retained if needed.
Run after render_rainquote.py, before qa_rainquote.py; already-correct files no-op.
"""
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MASTER=ROOT/'output/YourPath_AlreadyPlanned_LampReview/YourPath_AlreadyPlanned_LampReview_render.mp4'


def tags(path):
    p=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'stream=color_space,color_primaries,color_transfer','-of','json',str(path)],
        check=True,capture_output=True,text=True)
    return json.loads(p.stdout)['streams'][0]


def main():
    if all(tags(MASTER).get(k)=='bt709' for k in ('color_space','color_primaries','color_transfer')):
        print('BT709 tags already correct; no media changed');return
    assert MASTER.resolve().is_relative_to(ROOT/'output/YourPath_AlreadyPlanned_LampReview')
    before=hashlib.sha256(MASTER.read_bytes()).hexdigest()
    backup=MASTER.with_name('YourPath_AlreadyPlanned_LampReview_before_metadata_'+before[:10]+'.mp4')
    fixed=MASTER.with_name('YourPath_AlreadyPlanned_LampReview_metadata_fixed.mp4')
    command=['ffmpeg','-v','error','-y','-threads','2','-i',str(MASTER),
        '-map','0:v:0','-map','0:a:0','-c','copy','-bsf:v',
        'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',str(fixed)]
    subprocess.run(command,check=True)
    assert all(tags(fixed).get(k)=='bt709' for k in ('color_space','color_primaries','color_transfer'))
    if not backup.exists():shutil.copy2(MASTER,backup)
    fixed.replace(MASTER)
    receipt={'operation':'Lossless H264 VUI/container metadata correction',
             'input_sha256':before,'output_sha256':hashlib.sha256(MASTER.read_bytes()).hexdigest(),
             'backup':str(backup),'command':command}
    (MASTER.parent/'metadata_correction.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':main()
