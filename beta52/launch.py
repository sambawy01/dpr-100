#@title ▶ Start or resume DPR-100 Beta 5.2
from google.colab import drive
import datetime,subprocess,sys,time,traceback,json,os,re,tempfile
from pathlib import Path

drive.mount('/content/drive')
root=Path('/content/drive/MyDrive/DPR-100 Beta 5.2 GPU results')
root.mkdir(exist_ok=True)
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
journal=root/('run-'+stamp+'.log')
status=root/'PROGRESS.txt'
def log(line):
    line=re.sub(r'https?://\S+','[URL]',line)
    line=re.sub(r'hf_[A-Za-z0-9_]+','[redacted]',line)
    with journal.open('a') as f:
        f.write(time.strftime('%H:%M:%S',time.gmtime())+' '+line+'\n')
    print(line[-500:],flush=True)
def update(stage):
    try:
        counts=json.loads((root/'counts.json').read_text())
    except (ValueError,OSError):
        counts={}
    message=(f"DPR-100 Beta 5.2  |  {stage}\n"
             f"Probes {counts.get('probes',0)}/96   Recordings {counts.get('recordings',0)}/201\n"
             f"{counts.get('stage','Preparing')}\nUpdated {time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime())}\n"
             f"Log {journal.name}\n")
    tmp=root/'status.part'
    tmp.write_text(message)
    tmp.replace(status)
def supervise(source):
    log('Drive connected. Run '+stamp)
    update('Starting')
    try:
        with tempfile.TemporaryDirectory(dir='/content') as temp:
            script=Path(temp)/'worker.py'
            script.write_text(source)
            for attempt in range(1,4):
                tag=f'Attempt {attempt}/3'
                update(tag)
                log(tag)
                with (Path(temp)/'output').open('w') as out, (Path(temp)/'output').open() as inp:
                    proc=subprocess.Popen([sys.executable,'-u',str(script)],stdout=out,stderr=subprocess.STDOUT,
                                          env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2',HF_HUB_DISABLE_PROGRESS_BARS='1'))
                    try:
                        last=time.monotonic()
                        while True:
                            code=proc.poll()
                            text=inp.read()
                            if text:
                                log(text.rstrip())
                                last=time.monotonic()
                            update(tag)
                            if code is not None:break
                            if time.monotonic()-last>1800:
                                log('No worker output for 30 minutes. Restarting.')
                                proc.kill()
                            time.sleep(5)
                    finally:
                        if proc.poll() is None:
                            proc.kill()
                            proc.wait()
                if code==0:
                    counts=json.loads((root/'counts.json').read_text())
                    if counts.get('stage')!='VERIFIED' or counts['recordings']!=201 or counts['probes']!=96:
                        raise RuntimeError('Missing completion record')
                    update('COMPLETE')
                    log('COMPLETE · DPR52-events.jsonl.gz saved and verified in My Drive')
                    return
                log('Worker exit '+str(code))
                if code==42:raise RuntimeError('Select a GPU runtime, then press Play again.')
                if attempt<3:
                    update('Retry pending')
                    time.sleep(10*attempt)
            raise RuntimeError('Retry limit reached. See '+journal.name)
    except BaseException:
        log(traceback.format_exc())
        update('STOPPED · see log')
        raise
