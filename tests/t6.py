import asyncio, json, os, urllib.request
from playwright.async_api import async_playwright
BOIS=["Aisu","Basu","Harshit","Samanyu","Tushar"]
FS=open('mockfs.js').read()
B="http://127.0.0.1:8770"; URL=B+"/index.html"
os.makedirs("shots",exist_ok=True)
T_BEFORE="Date.UTC(2026,11,19,10,0)-Date.now()"; T_AFTER="Date.UTC(2026,11,19,13,0)-Date.now()"; T_XMAS="Date.UTC(2026,11,24,18,35)-Date.now()"
allstore=lambda:json.loads(urllib.request.urlopen(B+"/api/all").read())
errs=[]
async def newpage(b,n,w=1280,h=900,t=T_BEFORE):
  ctx=await b.new_context(viewport={"width":w,"height":h},device_scale_factor=1.5)
  await ctx.route("**/fonts.*/**",lambda r:r.abort())
  await ctx.route("**/open.spotify.com/**",lambda r:r.fulfill(status=200,content_type="text/html",body="<body style='margin:0;background:#282828;color:#fff;font:600 14px sans-serif;display:grid;place-items:center;height:100%'>Spotify player (test stub)</body>"))
  async def fb(r): await r.fulfill(status=200,content_type="application/javascript",body=FS if "app-compat" in r.request.url else "")
  await ctx.route("**/www.gstatic.com/**",fb)
  pg=await ctx.new_page()
  await pg.add_init_script(f"window.__T={t};")
  pg.on("pageerror",lambda e:errs.append((n,str(e))))
  pg.on("console",lambda m:m.type=="error" and "ERR_FAILED" not in m.text and errs.append((n,m.text)))
  await pg.goto(URL); await asyncio.sleep(.8)
  return pg
async def login(pg,n,code,new=True):
  await pg.click(f'#siNames [data-n="{n}"]'); await asyncio.sleep(.6)
  await pg.fill("#siCode",code)
  if new: await pg.fill("#siConf",code)
  await pg.click("#siGo"); await asyncio.sleep(1.8)
async def shot(pg,sel,name):
  el=await pg.query_selector(sel); await el.scroll_into_view_if_needed(); await asyncio.sleep(.3); await el.screenshot(path=f"shots/{name}.png")
async def settime(pages,expr):
  for pg in pages.values(): await pg.evaluate(f"window.__T={expr}")
  await asyncio.sleep(1.5)
async def main():
  urllib.request.urlopen(B+"/api/reset")
  async with async_playwright() as p:
    b=await p.chromium.launch()
    pages={}
    first=await newpage(b,"Aisu"); await first.screenshot(path="shots/01_who_are_you.png")
    # short code + mismatch
    await first.click('#siNames [data-n="Aisu"]'); await asyncio.sleep(.6)
    await first.fill("#siCode","123"); await first.click("#siGo"); print("short:",await first.text_content("#siErr"))
    await first.fill("#siCode","bandra123"); await first.fill("#siConf","bandra124"); await first.click("#siGo"); print("mismatch:",await first.text_content("#siErr"))
    await first.screenshot(path="shots/02_set_code.png")
    await first.fill("#siConf","bandra123"); await first.click("#siGo"); await asyncio.sleep(2)
    print("Aisu in:",await first.query_selector(".si") is None, await first.is_visible("#joinPanel"))
    pages["Aisu"]=first
    for n in BOIS[1:]:
      pg=await newpage(b,n); await login(pg,n,n.lower()+"2026"); pages[n]=pg
    print("all in:",[await pg.query_selector(".si") is None for pg in pages.values()])
    print("name chips locked:",await pages["Basu"].evaluate("[...document.querySelectorAll('#nameChips button')].filter(b=>!b.disabled).map(b=>b.dataset.n)"))
    data={"Aisu":("Aisurya Mishra","9940733267","Flat 1402, Sea Breeze, Bandstand Road, Bandra West","Mumbai","400050","Opposite the promenade","https://maps.app.goo.gl/AbCdEf123","Vinyl, good headphones, cold brew","Anything with glitter","2000"),
     "Basu":("Basu","9876500001","22, 3rd Cross, Koramangala 4th Block","Bangalore","560034","Next to Third Wave","","Sneakers size 10, gym stuff","Perfume","1000"),
     "Harshit":("Harshit V","9876500002","B-304, Prestige Shantiniketan, Whitefield","Bangalore","560048","","https://www.google.com/maps/place/Whitefield","Mechanical keyboard","Mugs","1000"),
     "Samanyu":("Samanyu","9876500003","House 12, PJ Extension","Davangere","577002","Behind the big temple","","Books, a nice hoodie","Marlboro Lights","500"),
     "Tushar":("Tushar Rohillah","9876500004","Flat 9C, DLF Phase 3","Gurugram","122002","Cyber Hub side","","Sunglasses","Condoms. Already stocked.","1000")}
    for n in BOIS:
      pg=pages[n];d=data[n]
      await pg.click(f'#nameChips [data-n="{n}"]')
      for f,v in zip(["fDname","fPhone","fAddr","fCity","fPin","fLand","fMaps","fWish","fNope"],d[:9]): await pg.fill("#"+f,v)
      if n=="Basu": await pg.set_input_files("#fPhoto","/home/claude/test/gate.png"); await asyncio.sleep(.8)
      await pg.click(f'#budgetChips [data-b="{d[9]}"]')
      await pg.click("#saveBtn"); await asyncio.sleep(1.5)
      fe=await pg.text_content("#formErr")
      if fe: print(n,"ERR",fe)
    st=allstore()
    plain=json.dumps({k:v for k,v in st.items() if k.startswith("data/")})
    print("private data encrypted in db:", not any(x in plain for x in ["Bandstand","Koramangala","9940733267","BEGIN","\"d\""]))
    # new device for Basu: wrong code then right code, details restored
    d2=await newpage(b,"Basu2",390,844)
    await d2.click('#siNames [data-n="Basu"]'); await asyncio.sleep(.6)
    print("returning shows no confirm:",not await d2.is_visible("#siConf"))
    await d2.fill("#siCode","wrongcode"); await d2.click("#siGo"); await asyncio.sleep(1.5); print("wrong code:",await d2.text_content("#siErr"))
    await d2.fill("#siCode","basu2026"); await d2.click("#siGo"); await asyncio.sleep(2.5)
    await d2.click("#editBtn"); await asyncio.sleep(.5)
    print("Basu on 2nd phone sees his address:",await d2.input_value("#fAddr"), "| photo:",await d2.is_visible("#photoPrev"))
    await d2.click("#cancelEdit")
    # reload keeps session
    await pages["Tushar"].reload(); await asyncio.sleep(2)
    print("reload stays signed in:",await pages["Tushar"].query_selector(".si") is None, await pages["Tushar"].is_visible("#lobbyPanel"))
    await settime(pages,T_AFTER)
    print("draw enabled:",not await pages["Harshit"].is_disabled("#drawBtn"))
    await pages["Harshit"].click("#drawBtn"); await asyncio.sleep(.3); await pages["Harshit"].click("#mYes"); await asyncio.sleep(4)
    got={n:(await pages[n].text_content("#gName")).strip().title() for n in BOIS}
    print(got)
    cur="Aisu";seen=set()
    for _ in range(5): seen.add(cur);cur=got[cur]
    print("single loop:",len(seen)==5 and cur=="Aisu")
    await asyncio.sleep(2)
    giver=[n for n in BOIS if got[n]=="Basu"][0]; gp=pages[giver]
    t=await gp.text_content("#gBody"); print("giver sees Basu address:", "Koramangala" in t, "| photo:", await gp.query_selector("#gBody .pic img") is not None)
    await shot(gp,"#matchPanel","03_match")
    st=allstore(); print("no names/addresses in shared:", not any(x in json.dumps({k:v for k,v in st.items() if k.startswith(("boxes","drops","game"))}) for x in BOIS+["Koramangala"]))
    await gp.fill("#etaIn","2026-12-23"); await gp.click("#ordBtn"); await asyncio.sleep(1)
    await gp.fill("#noteIn","Don't open early"); await gp.click("#noteBtn"); await asyncio.sleep(1.5)
    print("Basu 2nd phone sees order:",(await d2.text_content("#sBody")).strip()[:40])
    await d2.click("#rcvTog"); await asyncio.sleep(1.5)
    print("giver sees arrival:","They got the parcel" in await gp.text_content("#gReply"))
    await settime(pages,T_XMAS); await gp.click("#revTog"); await asyncio.sleep(2)
    await pages["Basu"].evaluate(f"window.__T={T_XMAS}"); await asyncio.sleep(1.5)
    print("Basu sees santa:",await pages["Basu"].text_content("#sName"))
    await pages["Aisu"].add_style_tag(content="*{animation-play-state:paused!important}")
    await pages["Aisu"].screenshot(path="shots/04_full.png",full_page=True)
    # owner booth
    print("owner panel Aisu:",await pages["Aisu"].is_visible("#ownerPanel"),"| Basu:",await pages["Basu"].is_visible("#ownerPanel"))
    pa=pages["Aisu"];await pa.click("#resetBtn");await pa.fill("#mInput","reset");await pa.click("#mYes");await asyncio.sleep(3)
    await pa.select_option("#spotSel","Samanyu");await pa.click("#spotBtn");await pa.fill("#mInput","reset");await pa.click("#mYes");await asyncio.sleep(2)
    st=allstore();print("Samanyu spot cleared:",not any(k.startswith("data/users/boi-Samanyu") or k=="members/boi-Samanyu" for k in st))
    s2=await newpage(b,"Sam2"); await s2.click('#siNames [data-n="Samanyu"]'); await asyncio.sleep(.8); print("Samanyu asked to set new code:",await s2.is_visible("#siConf"))
    print("lobby after reset:",await pages["Basu"].is_visible("#lobbyPanel"))
    m=await newpage(b,"m",390,844); print("mobile width:",await m.evaluate("document.documentElement.scrollWidth"))
    await m.screenshot(path="shots/05_mobile_gate.png")
    print("ERRORS:",errs)
    await b.close()
asyncio.run(main())
