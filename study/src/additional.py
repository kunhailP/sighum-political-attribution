from generative import run
import sys
for key in sys.argv[1:]:
 run(key,['bridge','stress','tags','mixed','direct'])
 if key in ['qwen','phi','olmo']:run(key,['bridge'],1)
