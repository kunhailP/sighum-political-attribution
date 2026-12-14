import models,concurrent.futures as cf
models.dirs.update({'olmo':'allenai/Olmo-3-7B-Instruct','phi':'microsoft/Phi-4-mini-instruct'})
with cf.ThreadPoolExecutor(2) as pool:list(pool.map(models.get,['olmo','phi']))
