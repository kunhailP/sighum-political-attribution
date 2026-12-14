from pathlib import Path
import os,sys,hashlib,requests,time,concurrent.futures as cf,json
dirs={'deberta':'MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli','roberta':'FacebookAI/roberta-large-mnli','qwen':'Qwen/Qwen3-4B-Instruct-2507','bart':'facebook/bart-large-mnli'}
pinned={'roberta': '2a8f12d27941090092df78e4ba6f0928eb5eac98', 'deberta': '6f5cf0a2b59cabb106aca4c287eed12e357e90eb', 'phi': 'cfbefacb99257ffa30c83adab238a50856ac3083', 'qwen': 'cdbee75f17c01a7cc42f958dc650907174af0554', 'olmo': '6e5971d9eba42665f5bd5a0fcf047f299ce1dccc'}
def get(key):
 p=Path('models')/key;p.mkdir(exist_ok=True)
 mid=dirs[key]
 a=requests.get('https://huggingface.co/api/models/'+mid+'/revision/'+pinned[key]+'?blobs=true',timeout=25)
 a.raise_for_status();j=a.json();assert j['sha']==pinned[key]
 (p/'hf_info.json').write_text(json.dumps(j))
 chosen=[f for f in j['siblings'] if f['rfilename'] in ['vocab.json','merges.txt','vocab.txt','spm.model','tokenizer.json','tokenizer_config.json','config.json','special_tokens_map.json','added_tokens.json','generation_config.json','model.safetensors.index.json','README.md','chat_template.jinja','sentencepiece.bpe.model'] or (f['rfilename'].endswith('.safetensors') and '/' not in f['rfilename'])]
 print(key,j['sha'],[x['rfilename'] for x in chosen],flush=True)
 def down(f):
  fn=f['rfilename'];out=p/fn;tmp=p/(fn+'.part')
  if out.exists() and out.stat().st_size==f['size']:
   if f.get('lfs'):
    with out.open('rb') as fh:
     if hashlib.file_digest(fh,'sha256').hexdigest()==f['lfs']['sha256']:return
   elif hashlib.sha1(b'blob '+str(f['size']).encode()+b'\0'+out.read_bytes()).hexdigest()==f['blobId']:return
  for i in range(4):
   try:
    u='https://huggingface.co/'+mid+'/resolve/'+j['sha']+'/'+fn
    with requests.get(u,stream=True,timeout=(18,95)) as r:
     r.raise_for_status()
     h=hashlib.sha256()
     with tmp.open('wb') as w:
      for chunk in r.iter_content(1024*1024):h.update(chunk);w.write(chunk)
    if tmp.stat().st_size!=f['size']:raise ValueError(f"size {tmp.stat().st_size} vs {f['size']}")
    if f.get('lfs'):assert h.hexdigest()==f['lfs']['sha256']
    else:assert hashlib.sha1(b'blob '+str(f['size']).encode()+b'\0'+tmp.read_bytes()).hexdigest()==f['blobId']
    tmp.rename(out);print('verified',key,fn,f['size'],flush=True);return
   except Exception as e:print('retry',key,fn,i,str(e)[:65],flush=True);time.sleep(i+1)
  raise ValueError(fn)
 with cf.ThreadPoolExecutor(4) as pool:list(pool.map(down,chosen))
 print('done',key,flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3) as pool:list(pool.map(get,sys.argv[1:]))

