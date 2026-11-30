import json,urllib.request,urllib.error,time,sys,base64
J,N=int(sys.argv[1]),int(sys.argv[2])
T=json.load(open('ideas_topics.json'))
P=json.load(open('peda.json'))
items=[(g,i,t,ped) for i,(ped,g,t) in enumerate(P)][J::N]
G={
"formal-letter":("a formal letter or email (ISLPR Writing Task 1)",160,"title = a clear subject line; ideas = the 2 main points of the body; problems = 1-2 reasons/issues behind the request; recs = 1-2 specific requests or actions you ask for","Use Dear .../Yours sincerely or faithfully, sign as Sam Ahmed"),
"semi-formal-email":("a semi-formal email to a colleague (ISLPR Writing Task 1)",150,"title = subject line; ideas = 2 main points; problems = 1-2 issues; recs = 1-2 requests/next steps","Start 'Hi <first name>,', friendly but professional, sign 'Thanks, Sam'"),
"informal-letter":("an informal email to a friend or family member (ISLPR Writing Task 1)",150,"title = subject line; ideas = 2 main things to tell; problems = 1-2 challenges mentioned; recs = 1-2 suggestions/invitations","Start 'Hi <name>,', warm natural tone, contractions OK, sign 'Sam'"),
"report":("a report (ISLPR Writing Task 2)",260,"title = report title; ideas = 2 main findings; problems = 1-2 problems identified; recs = 1-2 recommendations","Use headings: Introduction, Findings, Problems, Recommendations, Conclusion; include realistic figures"),
"article":("a newsletter/magazine article (ISLPR Writing Task 2)",260,"title = catchy article headline; ideas = 2 main points (one per body paragraph); problems = 1-2 challenges; recs = 1-2 practical tips/solutions","Engaging opening, headline at top, address readers directly sometimes"),
"letter-editor":("a letter to the editor of a newspaper (ISLPR Writing Task 2)",260,"title = the issue as a short headline; ideas = 2 arguments for your position; problems = 1-2 consequences of the current situation; recs = 1-2 actions you urge","Start 'Dear Editor,', refer to an article, persuasive, sign 'Yours faithfully, Sam Ahmed, Parramatta'"),
"essay":("a discussion essay / opinion piece (ISLPR Writing Task 2)",260,"title = essay title; ideas = 2 main arguments (one for, one against); problems = 1-2 risks or concerns; recs = 1-2 recommendations in your conclusion","Introduction with thesis, both sides fairly, evaluation, conclusion"),
"speech":("a speech (ISLPR Writing Task 2)",260,"title = speech title; ideas = 2 main messages; problems = 1-2 challenges the audience may face; recs = 1-2 pieces of advice/calls to action","Greet the audience, spoken style, rhetorical questions, thank the audience at the end"),
"proposal":("a proposal (ISLPR Writing Task 2)",260,"title = proposal title; ideas = 2 key features of the plan; problems = 1-2 needs the plan solves; recs = 1-2 recommended next steps","Use headings: Purpose, The need, The plan, Resources/costs, Benefits and recommendation"),
"program":("a program / schedule (ISLPR Writing Task 2)",250,"title = program title with date; ideas = 2 key sessions/activities; problems = 1-2 practical issues to plan for; recs = 1-2 notes for participants","Use times, places and staff names on each line, a purpose line at top, Notes at the end"),
"story":("a short story / personal narrative (ISLPR Writing Task 2)",260,"title = story title; ideas = 2 key events; problems = 1-2 complications; recs = 1-2 lessons learned","Past tense, orientation, complication, resolution, reflection; teaching context")}
def ask(p):
  for a in range(8):
    body={"model":"openai","messages":[{"role":"user","content":p}],"temperature":0.5,"seed":int(time.time()*1000)%100000+a,"referrer":"mamunbracu.github.io","private":True}
    try:
      d=json.load(urllib.request.urlopen(urllib.request.Request("https://text.pollinations.ai/openai",data=json.dumps(body).encode(),headers={"content-type":"application/json"}),timeout=150))
      c=d["choices"][0]["message"].get("content") or "";j=json.loads(c[c.find("{"):c.rfind("}")+1],strict=False)
      w=len(j.get("sample","").split())
      if w<120 or not j.get("ideas"):raise ValueError("short %d"%w)
      return j
    except urllib.error.HTTPError as e:
      ra=int(e.headers.get("retry-after") or 45);print("http",e.code,flush=True);time.sleep(ra+2)
    except Exception as e:
      print("err",e,flush=True);time.sleep(47)
out={}
for g,i,t,ped in items:
  kind,words,fields,style=G[g]
  p=f"""You are an expert ISLPR writing examiner in Australia helping a pre-service secondary Maths and IT teacher in Western Sydney prepare for ISLPR Level 4.
Topic: "{t}". Text type: {kind}. The pedagogy in focus is: {ped}. Use its correct terminology accurately (as used in NSW secondary schools and Australian teacher education).
0) what = a one-line plain-English definition of {ped} (max 20 words); terms = 5 to 6 key terms/phrases a Level 4 writer could use about it.
1) Make a quick PLAN as short NOTES (3 to 9 words each, NOT full sentences): {fields}. Make the ideas specific to secondary schools, classrooms and teaching.
2) Show how to turn idea 1 into a paragraph (PEEL): t = topic sentence, e = explanation sentence, x = a concrete example sentence from a school, l = linking sentence.
3) Write a model answer at ISLPR Level 4+ of about {words} words that uses EXACTLY those notes (both ideas, the problems and the recommendations). {style}. Natural Australian English, varied sentences, precise vocabulary, clear paragraphs separated by blank lines. No markdown symbols.
Reply with ONLY JSON: {{"what":"...","terms":["..."],"title":"...","ideas":["...","..."],"problems":["..."],"recs":["..."],"peel":{{"t":"...","e":"...","x":"...","l":"..."}},"sample":"..."}}"""
  j=ask(p)
  if j:j["ped"]=ped;j["genre"]=g;j["topic"]=t;out[f"p|{i}"]=j;print("ok",g,i,len(j["sample"].split()),flush=True)
  else:print("FAILED",g,i,flush=True)
print("B64OUT",base64.b64encode(json.dumps(out).encode()).decode(),flush=True)
