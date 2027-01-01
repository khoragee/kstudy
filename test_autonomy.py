import os,sys,json,tempfile,datetime,threading,time,hashlib,urllib.request,urllib.error
os.environ.update(KSTUDY_DATA=tempfile.mkdtemp(),KSTUDY_URL="https://x.example",PORT="18181",KSTUDY_TESTS="14")
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kstudy as k
TZ=datetime.timezone.utc; clock=[datetime.datetime(2027,1,1,15,0,tzinfo=TZ)]  # a Friday
k.now_local=lambda:clock[0]
k.time=type("T",(),{"time":staticmethod(lambda:clock[0].timestamp()),"sleep":staticmethod(lambda s:None)})
out=[];posts=[];other=[]
def tg(self,m,b,timeout=60):
    if m=="sendMessage":
        (posts if b["chat_id"]==-7 else out).append(b); return {"message_id":1}
    other.append((m,b)); return {"username":"kbot"}
k.Bot.tg=tg
box={};draft=["Week 1"]
def write(folder,name,text): box[name]=text; return str(1000+sorted(box).index(name)) if 0 else name
k.box_write=write; k.box_folder=lambda n,p="0":n; k.box_read=lambda i:draft[0] if i=="D" else box[i]
k.source_file=lambda page:{"id":"D","name":"weekly-update.txt"} if "weekly-update" in page else None
k.hold=k.let_sleep=lambda *a:None
stand={"fn":lambda page:(True,"")};runs=[0]
def rs(fid):
    runs[0]+=1; ok,q=stand["fn"](box[fid]); return {"passed":ok,"question":q,"kind":"fact","steps":[]}
k.run_standin=rs
plan=[{}]; asked=[0]
def ai(sy,u):
    if "Split them" in sy: return {"jobs":[{"title":"Weekly update","details":"Post weekly-update.txt in the group KStudy Test"},{"title":"Pay rent","details":"pay the rent"}]}
    asked[0]+=1
    if plan[0]=="down": raise k.Problem("AI down")
    return plan[0]
k.ask_ai=ai
b=k.Bot(); uid=[0]
def msg(t,frm=1,chat=None,kind="private"):
    n=len(out); uid[0]+=1
    b.careful(b.update,{"update_id":uid[0],"message":{"chat":{"id":chat or frm,"type":kind,"title":"KStudy Test"},"from":{"id":frm},"text":t}}); return [o["text"] for o in out[n:]]
def tap(d,frm=1):
    n=len(out); b.careful(b.update,{"update_id":0,"callback_query":{"id":"c","from":{"id":frm},"data":d}}); return [o["text"] for o in out[n:]]
def tick(): n=len(out); b.careful(b.tick); return [o["text"] for o in out[n:]]
def btn(i=0): return out[-1]["reply_markup"]["inline_keyboard"][i][0]["callback_data"]
msg("/start "+b.code); msg("/link@kbot",chat=-7,kind="supergroup")
# 1 learns alone, asks only when stuck
stand["fn"]=lambda p:(True,"") if "rent" not in p or "GTB" in p else (False,"How do I pay it?")
r=msg("weekly post and the rent"); print(r)
assert "testing myself" in r[0] and "Weekly update" in r[1] and "How do I pay" in r[2] and runs[0]==4
r=msg("Use the GTB app"); print(r); assert "Cleared on my own: Pay rent" in r[1] and runs[0]==7
# 2 plain English -> plan -> one tap
plan[0]={"kind":"going_away","back":"2027-01-04 09:00","do":[{"job":1,"date":"2027-01-03","time":"10:00"},{"job":2,"date":"2027-01-03","time":"10:00"},{"job":9,"date":"x","time":"y"}]}
r=msg("I'm off till Monday, post the update Sunday at 10 and pay the rent"); print(r[0])
assert "Sun 03 Jan at 10:00" in r[0] and "stay with a human" in r[0] and not b.s["away"] and not b.job(1).get("auto")
y=btn(); assert tap(y,frm=66)==[] and not b.s["away"]
r=tap(y); print(r[-1]); assert b.s["away"] and "until 2027-01-04 09:00" in r[-1] and not b.job(2).get("auto")
assert "out of date" in tap(y)[0]
# 3 nothing early, heads-up the day before, acts, comes back by itself
assert tick()==[] and posts==[]
clock[0]=datetime.datetime(2027,1,2,10,15,tzinfo=TZ); assert tick()==[]
clock[0]=datetime.datetime(2027,1,3,10,0,tzinfo=TZ); tick(); tick(); assert [p["text"] for p in posts]==["Week 1"],posts
clock[0]=datetime.datetime(2027,1,4,9,0,tzinfo=TZ); r=tick(); print(r[0]); assert "Welcome back" in r[0] and "Posted to KStudy Test" in r[0] and not b.s["away"]
assert not b.job(1)["auto"] and tick()==[]
# 4 stale draft: warned in time, then refuses to repeat
plan[0]={"kind":"schedule","back":"","do":[{"job":1,"date":"2027-01-05","time":"10:00"}]}
r=msg("post the update tomorrow at 10"); assert "Yes, go"==out[-1]["reply_markup"]["inline_keyboard"][0][0]["text"]
assert "scheduled" in msg("yes")[0]
clock[0]=datetime.datetime(2027,1,4,11,0,tzinfo=TZ); r=tick(); print(r); assert "Heads up" in r[0] and tick()==[]
draft[0]="Week 2"; clock[0]=datetime.datetime(2027,1,5,10,0,tzinfo=TZ); r=tick(); print(r); assert "your call" in r[0] and len(posts)==1
d=btn(); draft[0]="Week 2b"; assert "changed" in tap(d)[0] and len(posts)==1
draft[0]="Week 2"; assert "Posted" in tap(d)[0] and len(posts)==2; assert "already posted" in tap(d)[0] and len(posts)==2
# 5 refuses when the last check fails
plan[0]={"kind":"going_away","back":"","do":[{"job":1,"date":"2027-01-06","time":"10:00"}]}; draft[0]="Week 3"
msg("I'm away, post it tomorrow at 10"); tap(btn()); old=stand["fn"]; stand["fn"]=lambda p:(False,"Which group?")
clock[0]=datetime.datetime(2027,1,6,10,0,tzinfo=TZ); tick(); assert len(posts)==2
plan[0]={"kind":"coming_back"}; r=msg("im back"); print(r[0]); assert "Which group?" in r[0]
# 6 daily limit, and it recovers by itself
stand["fn"]=old; clock[0]=datetime.datetime(2027,1,7,8,0,tzinfo=TZ); b.s["tests"]={"day":"2027-01-07","n":14}; n=runs[0]
r=tick(); print(r); assert "today's tests" in r[0] and runs[0]==n
clock[0]=datetime.datetime(2027,1,7,9,0,tzinfo=TZ); assert tick()==[] and runs[0]==n
clock[0]=datetime.datetime(2027,1,8,8,0,tzinfo=TZ); r=tick(); print(r); assert "Cleared on my own" in r[0]
# 7 unclear or failing AI never acts
plan[0]={"kind":"going_away","back":"garbage","do":[{"job":1,"date":"2027-01-09","time":""}]}; assert "What day and time" in msg("I'm off, post the update")[0] and not b.s["plan"]
plan[0]={"kind":"schedule","do":[{"job":1,"date":"2020-01-01","time":"10:00"}]}; assert "passed" in msg("post it today at 10")[0]
plan[0]="down"; assert "isn't answering" in msg("I'm away till friday")[0] and not b.s["away"]
plan[0]={"kind":"other"}; c=asked[0]; assert "password" in msg("my password is hunter2")[0]
# 8 the sleeping version: wrong key refused, messages survive on disk, no repeats
del b; threading.Thread(target=k.serve,daemon=True).start()
import time as T; T.sleep(1)
def post(path,body,key,h="X-Telegram-Bot-Api-Secret-Token"):
    try: return urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:18181"+path,json.dumps(body).encode(),{h:key,"Content-Type":"application/json"}),timeout=10).status
    except urllib.error.HTTPError as e: return e.code
key=k.local_key("hook_key"); u={"update_id":9000,"message":{"chat":{"id":1,"type":"private"},"from":{"id":1},"text":"/jobs"}}
assert [m for m,_ in other if m=="setWebhook"] and post("/telegram",u,"bad")==403 and post("/tick",{},"bad","X-KStudy-Key")==403
n=len(out); assert post("/telegram",u,key)==200 and post("/telegram",u,key)==200; T.sleep(.6); assert len(out)==n+1,(len(out)-n); print(out[-1]["text"])
assert k.wake()==0 and not os.listdir(os.path.join(k.DATA,"inbox"))
print("AUTONOMY: ALL PASSED")
