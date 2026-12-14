from generative import run
for key in ['roberta','deberta','qwen','phi','olmo']:
 run(key,['swapped','compare'])
