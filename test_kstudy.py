import json, os, re, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from email.parser import BytesParser
files={}; folders={"9":("kstudy","0")}; sent=[]; inbox=[]; n=[100]; ai=[0]; edits=[]; posts=[]; menu=[]; calls=[]
class H(BaseHTTPRequestHandler):
    def out(s,o,c=200,raw=None):
        b=raw if raw is not None else json.dumps(o).encode(); s.send_response(c); s.send_header("Content-Length",str(len(b))); s.end_headers(); s.wfile.write(b)
    def log_message(s,*a): pass
    def do_GET(s):
        p=s.path.split("?")[0]; b="http://127.0.0.1:%d"%PORT
        if p=="/list": return s.out({"connections":[{"provider":"box","gateway_base_url":b+"/box"},{"provider":"custom_api","upstream_host":"api.telegram.org","gateway_base_url":b+"/tg"},{"provider":"openrouter","gateway_base_url":b+"/or"}]})
        if p=="/tg/getMe": return s.out({"ok":True,"result":{"username":"mockbot"}})
        m=re.match(r"/box/2.0/folders/(\d+)/items",p)
        if m:
            e=[{"type":"folder","id":i,"name":v[0]} for i,v in folders.items() if v[1]==m[1]]+[{"type":"file","id":i,"name":v[0]} for i,v in files.items() if v[1]==m[1]]
            return s.out({"total_count":len(e),"entries":e})
        m=re.match(r"/box/2.0/files/(\d+)/content",p)
        if m: return s.out(0,raw=files[m[1]][2].encode())
        s.out({},404)
    def do_POST(s):
        body=s.rfile.read(int(s.headers["Content-Length"])); p=s.path
        if p=="/box/2.0/folders":
            j=json.loads(body); n[0]+=1; folders[str(n[0])]=(j["name"],j["parent"]["id"]); return s.out({"id":str(n[0])},201)
        if p.startswith("/box/upload"):
            msg=BytesParser().parsebytes(b"Content-Type: "+s.headers["Content-Type"].encode()+b"\r\n\r\n"+body); a,f=msg.get_payload()
            at=json.loads(a.get_payload()); t=f.get_payload(decode=True).decode().rstrip("\r\n")+"\n"
            m=re.search(r"files/(\d+)/content",p)
            if m: i=m[1]; files[i]=(files[i][0],files[i][1],t)
            else: n[0]+=1; i=str(n[0]); files[i]=(at["name"],at["parent"]["id"],t)
            return s.out({"entries":[{"id":i}]},201)
        if p=="/tg/getUpdates":
            o=json.loads(body)["offset"]; r=[u for u in inbox if u["update_id"]>=o]
            if not r: time.sleep(.1)
            return s.out({"ok":True,"result":r})
        if p=="/tg/getMe": return s.out({"ok":True,"result":{"username":"mockbot"}})
        if p=="/tg/sendMessage" and json.loads(body)["chat_id"]==-7: posts.append(json.loads(body)["text"]); return s.out({"ok":True,"result":{}})
        if p in ("/tg/deleteWebhook","/tg/setWebhook","/tg/answerCallbackQuery"): calls.append((p,json.loads(body))); return s.out({"ok":True,"result":True})
        if p=="/tg/setMyCommands": menu.append(json.loads(body)["commands"]); return s.out({"ok":True,"result":True})
        if p=="/tg/sendMessage": sent.append(json.loads(body)["text"]); return s.out({"ok":True,"result":{"message_id":5}})
        if p=="/tg/editMessageText": edits.append(json.loads(body)["text"]); return s.out({"ok":True,"result":True})
        if p=="/or/api/v1/chat/completions":
            ai[0]+=1
            if ai[0]==4: time.sleep(3); return
            if ai[0]==2: return s.out({"error":"busy"},429)
            ms=json.loads(body)["messages"]; sy,u=ms[0]["content"],ms[1]["content"]
            if "Split them" in sy: r={"jobs":[{"title":"Update client site","details":"client site needs the banner changed on Monday"},{"title":"Pay rent","details":"rent is due on the 5th, transfer from the GTB app to Mr Obi"},{"title":"Liar job","details":"water the plants"}]}
            elif "Update client" in u and "Weekly" not in u: r={"can_do":True,"steps":[{"do":"log in","quote":"Vercel team khorrage-dev"}],"missing":""} if "khorrage-dev" in u else {"can_do":False,"steps":[],"missing":"Which Vercel account?"}
            elif "Box file called Landlord" in u: r={"can_do":True,"steps":[{"do":"pay","quote":"ACME 0011" if "ACME 0011" in u else "Bank transfer"}],"missing":"","files":["Landlord"]}
            elif "Weekly" in u: r={"can_do":True,"steps":[{"do":"post","quote":"folder called Updates"}],"missing":"","files":["Updates","Telegram community"]}
            elif "Pay rent" in u: r={"can_do":True,"steps":[{"do":"pay","quote":"transfer from the GTB  app"}],"missing":""}
            elif "Liar" in u: r={"can_do":True,"steps":[{"do":"use the blue can","quote":"use the blue can"}],"missing":""}
            else: r={"ok":True}
            return s.out({"choices":[{"message":{"content":"Sure!\n```json\n"+json.dumps(r)+"\n```"}}]})
        s.out({},404)
srv=ThreadingHTTPServer(("127.0.0.1",0),H); PORT=srv.server_port; threading.Thread(target=srv.serve_forever,daemon=True).start()
d=tempfile.mkdtemp(); env=dict(os.environ,SPRITES_GATEWAY="http://127.0.0.1:%d"%PORT,KSTUDY_DATA=d,KSTUDY_BACKOFF="0",KSTUDY_AUTO="0",KSTUDY_AI_TIMEOUT="1.5",PYTHONUNBUFFERED="1")
K=os.path.join(os.path.dirname(os.path.abspath(__file__)),"kstudy.py")
print(subprocess.run([sys.executable,K,"check"],env=env,capture_output=True,text=True).stdout)
def bot(extra={}):
    p=subprocess.Popen([sys.executable,K],env=dict(env,**extra),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True); return p
uid=[0]
def send(t,chat=1,kind="private",want=1,frm=1):
    k=len(sent); uid[0]+=1; inbox.append({"update_id":uid[0],"message":{"chat":{"id":chat,"type":kind,"title":"KStudy Test"},"from":{"id":frm},"text":t}})
    end=time.time()+(20 if want else 1)
    while time.time()<end and (len(sent)<k+want or not want): time.sleep(.05)
    time.sleep(.2); return sent[k:]
p=bot(); code=p.stdout.readline().split()[-1]
assert send("/start wrong",chat=66,want=0)==[]
assert "cover for you" in send("/start "+code)[0]
assert "can't work for you" in send("/jobs",chat=66)[0] and send("/jobs",chat=66,want=0)==[]; assert len(menu[0])==11
assert send("/drill",kind="group",want=0)==[]
print(send("client site..., rent..., plants"));
r=send("/drill",want=3); print(*r,sep="\n--\n")
assert "1/3 passed" in r[1] and "Which Vercel" in r[2]
assert "didn't save" in send("password is hunter2")[0]
r=send("Vercel team khorrage-dev, login is in the shared vault",want=3); print(*r,sep="\n--\n")
assert "✅ 1" in r[1] and "guessing" in r[2]
send("/skip"); send("/delete 3")
for _ in range(2): r=send("/drill",want=2)
print(r); assert "2/2" in r[1] and "cleared" in r[1]
p.kill()
# separate stand-in server
S="s"*20; e2=dict(env,KSTUDY_SECRET=S,PORT="18080"); sp=subprocess.Popen([sys.executable,K,"standin"],env=e2,stdout=subprocess.DEVNULL); time.sleep(1)
p=bot({"KSTUDY_STANDIN_URL":"http://127.0.0.1:18080","KSTUDY_SECRET":S}); r=send("/drill",want=2); print(r); assert "separate" in r[0] and "2/2" in r[1]; p.kill()
p=bot({"KSTUDY_STANDIN_URL":"http://127.0.0.1:18080","KSTUDY_SECRET":"bad"}); r=send("/drill",want=2); print(r); assert "not counted" in r[1]; p.kill(); sp.kill()
p=bot()
send("/edit 1 Weekly post. The draft is in the Box folder called Updates, and it goes out at 10am.")
send("/edit 2 Bank transfer to Mr Obi. His account details are in the Box file called Landlord.")
r=send("/drill",want=3); print(*r,sep="\n--\n"); assert "0/2" in r[1] and "Updates" in r[2]
folders["900"]=("Updates","9"); r=send("done",want=3); print(*r,sep="\n--\n"); assert "empty" in r[2]
files["901"]=("draft.md","900","hi"); r=send("Done.",want=3); print(*r,sep="\n--\n"); assert "✅ 1" in r[1] and "Landlord" in r[2]
files["902"]=("Landlord.txt","9","ACME 0011"); r=send("done",want=2); print(r); assert "✅ 2" in r[1]
assert "Extra" not in files[[k for k,v in files.items() if v[0].startswith("job-02")][0]][2]
p.kill(); print(edits[-2:]); print([v[0] for v in files.values()]); print(list(files.values())[0][2]); 
import datetime
p=bot()
assert send("/link@mockbot",chat=-7,kind="supergroup",want=0,frm=66)==[]
assert "Linked" in send("/link@mockbot",chat=-7,kind="supergroup")[0]
print(send("/auto 1 mon 10:00")); 
send("/edit 1 Weekly post. In the Telegram group called KStudy Test, copy weekly-update.txt from the Box folder called Updates at 10am.")
assert "allowed" in send("/draft 1")[0]
files["901"]=("weekly-update.txt","900","Week 1 news")
send("/drill",want=2); assert "Week 1 news" in send("/draft 1")[0]
files["901"]=("weekly-update.txt","900","Week 2 news")
assert "changed" in send("/approve 1",want=2)[0] and posts==[]
send("/approve 1"); assert posts==["Week 2 news"]
L=datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=1); D=["mon","tue","wed","thu","fri","sat","sun"][L.weekday()]
A="/auto 1 %s %s"%(D,L.strftime("%H:%M"))
files["901"]=("weekly-update.txt","900","Week 3 news")
r=send(A); assert "1/3" in r[0]
time.sleep(1); assert len(posts)==1
r=send("/away",want=4); print(r[-1]); time.sleep(1.5); assert len(posts)==1
r=send("/back"); print(r); assert "Not cleared" in r[0]
send("/drill",want=2); send(A)
r=send("/away",want=4); time.sleep(4); print(r[-1],posts); assert posts[-1]=="Week 3 news" and len(posts)==2
time.sleep(1); r=send("/back"); print(r); assert "/wrong 1" in r[0]
send(A); send("/away",want=4); time.sleep(3); r=send("/back"); print(r); assert "repeat" in r[0] and len(posts)==2
r=send("/wrong 1"); assert "lost permission" in r[0]; assert "question" in send("done")[0]
p.kill(); print([v[0] for v in files.values()][-6:])
import urllib.request,urllib.error
def hit(path,body=None,h={}):
    try:
        with urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:18080"+path,data=json.dumps(body).encode() if body else None,headers=h),timeout=30) as x: return x.status,x.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
sp=subprocess.Popen([sys.executable,K,"standin"],env=e2,stdout=subprocess.DEVNULL); time.sleep(1)
assert b"covers for you" in hit("/")[1] and hit("/health")[0]==200 and hit("/state.json")[0]==404
assert hit("/drill",{"file_id":"1"})[0]==403
N="Bank transfer to Mr Obi, details are in the Box file called Landlord."
x=json.loads(hit("/try",{"note":N,"files":[]})[1]); print(x["question"]); assert not x["passed"] and "sample" in x["question"]
c=ai[0]; x=json.loads(hit("/try",{"note":N,"files":["Landlord.txt"]})[1]); assert ai[0]==c+1,"a pass costs one call"
c=ai[0]; x=json.loads(hit("/try",{"note":"Liar job water the plants","files":[]})[1]); assert not x["passed"] and ai[0]==c+2
assert b"password" in hit("/try",{"note":"my password is hunter2 ok"})[1]
assert hit("/try",{"note":"short"})[0]==400 and hit("/try",[1])[0]==400
k=[hit("/try",{"note":N,"files":["Landlord.txt"]})[0] for _ in range(5)]; print(k); assert k[-1]==429
c=ai[0]; x=json.loads(hit("/try",{"note":"Rent is due on the 5th. Pay it to the landlord.","files":["Landlord.txt","weekly-update.txt"]})[1]); assert x["saved"] and "amount" in x["question"] and ai[0]==c
x=hit("/try",{"note":N,"files":[]}); assert x[0]==200 and ai[0]==c, "missing file is free and unlimited"
sp.kill(); print([v[2] for v in files.values() if v[0].startswith("receipt")][-1]); print("ALL PASSED")
