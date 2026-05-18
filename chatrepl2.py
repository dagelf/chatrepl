import json, urllib.request, termios, tty, sys, time

# Persistence
S=lambda c,f:open(f,'w').write('\n'.join(map(json.dumps,c)))
L=lambda f:list(map(json.loads,open(f)))
A=lambda m,f:open(f,'a').write(json.dumps(m)+'\n')

# input thats multiline paste aware 
def I(p="⟩ "):
    print(p,end='',flush=True);t=termios.tcgetattr(0)
    try:
        tty.setraw(0);b="";l=0
        while 1:
            c=sys.stdin.read(1);n=time.time();d=(n-l)if b else 9e9;l=n
            if c in'\r\n':
                if d<.03:b+='\n';print()
                else:print();return b
            elif c in'\x7f\x08'and b:b=b[:-1];print('\b \b',end='')
            elif c=='\x03':raise KeyboardInterrupt
            elif c=='\x04':raise EOFError
            else:b+=c;print(c,end='',flush=True)
    finally:termios.tcsetattr(0,termios.TCSADRAIN,t)

# API call 
def ask(msgs,u="http://localhost:11436/v1"):
    r=urllib.request.Request(f"{u}/chat/completions",
        data=json.dumps({"model":model,"messages":msgs,"stream":False}).encode(),
        headers={"Content-Type":"application/json"})
    return json.loads(urllib.request.urlopen(r).read())["choices"][0]["message"]["content"]

def run(f,s):
    while 1:
        u=I()
        if u.lower()in'qx':break
        if not u.strip():continue
        A({"role":"user","content":u},f)
        r=ask([s]+L(f))
        print(r);A({"role":"assistant","content":r},f)

# Bootstrap
s={"role":"system","content":"You are a partner. Think out loud."}
run("soul.jsonl",s)

def chat(msgs,u="http://localhost:11436/v1"):
    r=urllib.request.Request(f"{u}/chat/completions",
        data=json.dumps({"model":model,"messages":msgs,"stream":True}).encode(),
        headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(r) as resp:
        for line in resp:
            if line.startswith(b'data: '):
                d=line[6:]
                if d==b'[DONE]\n':break
                j=json.loads(d)
                if c:=j['choices'][0].get('delta',{}).get('content'):
                    print(c,end='',flush=True);yield c
