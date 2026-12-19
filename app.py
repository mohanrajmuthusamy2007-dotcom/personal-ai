import re
import json
import threading
import webbrowser

from flask import Flask, request, jsonify

# ---------------------------------------------------------------- DATA
data = [
    {'question': 'What is my name?', 'answer': 'Your name is Mohan.'},
    {'question': 'What is my age?', 'answer': 'Your age is 19.'},
    {'question': 'Where do I live?', 'answer': 'You live in Coimbatore, Tamil Nadu.'},
    {'question': 'What is my school name?', 'answer': 'Your school name is Government Higher Secondary School, Anukkur.'},
    {'question': 'What is my college name?', 'answer': 'Your college name is Kathir College of Engineering, Coimbatore.'},
    {'question': 'What is my department?', 'answer': 'Your department is B.E. CSE.'},
    {'question': 'What is my course?', 'answer': 'Your course is Artificial Intelligence and Machine Learning.'},
    {'question': 'What is my email?', 'answer': 'Your email is mohanrajmohanraj23022007@gmail.com.'},
    {'question': 'Where is my college?', 'answer': 'Your college is located in Neelambur, Coimbatore.'},
    {'question': 'What is my aim?', 'answer': 'My aim is to become a Software Engineer.'},
    {'question': 'What is my favourite food?', 'answer': 'My favourite food is biryani.'},
    {'question': 'What are my hobbies?', 'answer': 'My hobbies are craft work, listening to music and dancing.'},
]

URL = "http://127.0.0.1:5000"

# ---------------------------------------------------------------- MATCHING
def normalize(q):
    q = q.lower().strip()
    q = re.sub(r"[^a-z0-9\s]", "", q)
    return re.sub(r"\s+", " ", q)


# Dictionary ONLY from DATA - exact match, nothing else is allowed
QMAP = {normalize(d["question"]): d["answer"] for d in data}


def ask(q):
    if not isinstance(q, str):
        return "Something went wrong"
    return QMAP.get(normalize(q), "Something went wrong")


# ---------------------------------------------------------------- UI
HTML = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mohan AI</title>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;700;800&family=DM+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{--teal:#0F2A2E;--teal2:#1B4249;--cream:#F3EBDD;--paper:#FBF7EF;--gold:#F2A93B;--ink:#10272B;--mut:#5F7377}
*{box-sizing:border-box}
html,body{height:100%}
body{margin:0;font-family:'DM Sans',system-ui,sans-serif;color:var(--ink);background:var(--cream)}
:focus-visible{outline:3px solid var(--gold);outline-offset:2px}

/* ---------- splash ---------- */
#splash{position:fixed;inset:0;z-index:10;background:var(--teal);display:grid;place-content:center;justify-items:center;gap:28px;
  transition:transform .9s cubic-bezier(.77,0,.18,1)}
#splash.hide{transform:translateY(-100%)}
.kolam{display:grid;grid-template-columns:repeat(7,18px);gap:10px}
.kolam i{width:18px;height:18px;border-radius:50%;background:var(--gold);transform:scale(0);opacity:0;
  animation:pop .6s cubic-bezier(.3,1.6,.5,1) forwards}
.kolam i.off{visibility:hidden}
.kolam i.alt{background:var(--cream)}
@keyframes pop{to{transform:scale(1);opacity:1}}
.name{font:800 clamp(44px,12vw,84px)/1 'Bricolage Grotesque',sans-serif;color:var(--cream);display:flex;overflow:hidden;padding-bottom:6px}
.name span{display:inline-block;transform:translateY(110%);animation:rise .7s cubic-bezier(.2,.8,.2,1) forwards}
@keyframes rise{to{transform:none}}
.tag{color:#9DB5B8;font-size:15px;opacity:0;animation:fade .6s 1.7s forwards}
@keyframes fade{to{opacity:1}}

/* ---------- app ---------- */
.app{max-width:860px;height:100dvh;margin:0 auto;display:flex;flex-direction:column;padding:0 16px}
header{display:flex;align-items:center;gap:14px;padding:20px 4px 16px}
.logo{width:46px;height:46px;border-radius:50%;background:var(--teal);color:var(--gold);display:grid;place-items:center;font:800 22px 'Bricolage Grotesque'}
h1{margin:0;font:800 24px 'Bricolage Grotesque',sans-serif;letter-spacing:-.01em}
.status{display:flex;align-items:center;gap:8px;font-size:14px;color:var(--mut);margin-top:2px}
.status i{width:8px;height:8px;border-radius:50%;background:#1F9D63;box-shadow:0 0 0 0 rgba(31,157,99,.5);animation:pulse 2s infinite}
@keyframes pulse{70%{box-shadow:0 0 0 8px rgba(31,157,99,0)}100%{box-shadow:0 0 0 0 rgba(31,157,99,0)}}

#msgs{flex:1;overflow-y:auto;padding:12px 4px;display:flex;flex-direction:column;gap:12px;scroll-behavior:smooth}
.msg{max-width:78%;padding:13px 17px;line-height:1.55;font-size:16px;overflow-wrap:anywhere;animation:in .35s cubic-bezier(.2,.8,.2,1)}
@keyframes in{from{opacity:0;transform:translateY(10px) scale(.97)}}
.user{align-self:flex-end;background:var(--teal);color:var(--cream);border-radius:20px 20px 4px 20px;transform-origin:bottom right}
.bot{align-self:flex-start;background:var(--paper);border:1px solid #E6DCC8;border-radius:20px 20px 20px 4px;transform-origin:bottom left}
.typing span{display:inline-block;width:8px;height:8px;margin:0 2px;border-radius:50%;background:var(--teal2);animation:bounce 1s infinite}
.typing span:nth-child(2){animation-delay:.15s}.typing span:nth-child(3){animation-delay:.3s}
@keyframes bounce{0%,60%,100%{transform:none;opacity:.4}30%{transform:translateY(-6px);opacity:1}}
.caret::after{content:"";display:inline-block;width:2px;height:1em;background:var(--gold);margin-left:2px;vertical-align:-2px;animation:blinkc .8s steps(1) infinite}
@keyframes blinkc{50%{opacity:0}}

.chips{display:flex;gap:10px;overflow-x:auto;padding:10px 4px;scrollbar-width:none}
.chips::-webkit-scrollbar{display:none}
.chip{flex:none;font:500 14px 'DM Sans';color:var(--teal);background:var(--paper);border:1.5px solid var(--teal);border-radius:999px;padding:0 16px;min-height:44px;cursor:pointer;transition:background .2s,color .2s,transform .2s}
.chip:hover{background:var(--teal);color:var(--cream);transform:translateY(-2px)}

form{display:flex;gap:10px;padding:6px 0 18px}
input{flex:1;min-width:0;height:54px;border:2px solid #D9CDB4;background:var(--paper);border-radius:16px;padding:0 20px;font:400 16px 'DM Sans';color:var(--ink);transition:border-color .2s}
input:focus{outline:none;border-color:var(--teal)}
.send{height:54px;padding:0 24px;border:0;border-radius:16px;background:var(--gold);color:var(--teal);font:700 16px 'DM Sans';cursor:pointer;transition:transform .15s}
.send:hover{transform:scale(1.04)}.send:active{transform:scale(.96)}
.send:disabled{opacity:.5;cursor:wait}
@media(max-width:600px){.msg{max-width:90%}.send{padding:0 18px}}
@media(prefers-reduced-motion:reduce){*{animation-duration:.01s!important;animation-delay:0s!important;transition-duration:.01s!important}}
</style></head>
<body>

<div id="splash" aria-hidden="true">
  <div class="kolam" id="kolam"></div>
  <div class="name"><span style="animation-delay:.9s">M</span><span style="animation-delay:1s">o</span><span style="animation-delay:1.1s">h</span><span style="animation-delay:1.2s">a</span><span style="animation-delay:1.3s">n</span></div>
  <div class="tag">Personal assistant is waking up…</div>
</div>

<div class="app">
  <header>
    <div class="logo">M</div>
    <div><h1>Mohan AI</h1><div class="status"><i></i>Online</div></div>
  </header>
  <div id="msgs" aria-live="polite"></div>
  <div class="chips" id="chips"></div>
  <form id="f">
    <input id="q" placeholder="Ask anything about Mohan…" aria-label="Your question" autocomplete="off">
    <button class="send" id="s">Ask</button>
  </form>
</div>

<script>
const QS = __QUESTIONS__;
const msgs=document.getElementById('msgs'), q=document.getElementById('q'), s=document.getElementById('s'), chips=document.getElementById('chips');

/* splash: kolam dots grow outward from the centre */
const kolam=document.getElementById('kolam');
for(let y=0;y<7;y++)for(let x=0;x<7;x++){
  const d=Math.abs(x-3)+Math.abs(y-3), i=document.createElement('i');
  if(d>3) i.className='off'; else {
    if(d%2) i.className='alt';
    i.style.animationDelay=(d*0.12)+'s';
  }
  kolam.appendChild(i);
}
setTimeout(()=>{
  document.getElementById('splash').classList.add('hide');
  botSay('Vanakkam! 👋 Ask me anything about Mohan.');
  q.focus();
}, 3000);

/* chips */
QS.forEach(t=>{
  const b=document.createElement('button'); b.type='button'; b.className='chip'; b.textContent=t;
  b.onclick=()=>send(t); chips.appendChild(b);
});

function add(cls){
  const d=document.createElement('div'); d.className='msg '+cls;
  msgs.appendChild(d); msgs.scrollTop=msgs.scrollHeight; return d;
}
function typewrite(el,text,done){
  el.classList.add('caret'); let i=0;
  const t=setInterval(()=>{
    el.textContent=text.slice(0,++i); msgs.scrollTop=msgs.scrollHeight;
    if(i>=text.length){clearInterval(t); el.classList.remove('caret'); done&&done();}
  }, 22);
}
function botSay(text){ typewrite(add('bot'),text); }

async function send(text){
  text=text.trim(); if(!text||s.disabled) return;
  add('user').textContent=text; q.value=''; s.disabled=true;
  const t=add('bot typing'); t.innerHTML='<span></span><span></span><span></span>';
  let answer;
  try{
    const r=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:text})});
    answer=(await r.json()).answer;
  }catch(e){ answer='Something went wrong'; }
  t.classList.remove('typing'); t.textContent='';
  typewrite(t,answer,()=>{s.disabled=false; q.focus();});
}
document.getElementById('f').addEventListener('submit',e=>{e.preventDefault();send(q.value)});
</script></body></html>"""

# ---------------------------------------------------------------- SERVER
app = Flask(__name__)
PAGE = HTML.replace("__QUESTIONS__", json.dumps([d['question'] for d in data]))


@app.route("/")
def home():
    return PAGE


@app.route("/ask", methods=["POST"])
def ask_route():
    qn = (request.get_json(silent=True) or {}).get("question", "").strip()
    if not qn:
        return jsonify(answer="Please type a question.")
    return jsonify(answer=ask(qn))


if __name__ == "__main__":
    # Browser auto-ah open aagum (server start aana 1.5 sec apram)
    threading.Timer(1.5, lambda: webbrowser.open(URL)).start()
    print("Website open aagudhu ->", URL)
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)