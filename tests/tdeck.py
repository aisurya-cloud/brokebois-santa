import asyncio,math
from playwright.async_api import async_playwright
FS=open('mockfs.js').read()
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
    for w,h,n in [(1280,900,"d"),(390,844,"m")]:
      ctx=await b.new_context(viewport={"width":w,"height":h},device_scale_factor=2,has_touch=(n=="m"))
      await ctx.route("**/fonts.*/**",lambda r:r.abort())
      async def fb(r): await r.fulfill(status=200,content_type="application/javascript",body=FS if "app-compat" in r.request.url else "")
      await ctx.route("**/www.gstatic.com/**",fb)
      await ctx.route("**/open.spotify.com/**",lambda r:r.fulfill(status=200,content_type="text/html",body="<body style='margin:0;background:#282828;color:#fff;font:600 14px sans-serif;display:grid;place-items:center;height:100%'>Spotify player (fallback)</body>"))
      pg=await ctx.new_page();errs=[];pg.on("pageerror",lambda e:errs.append(str(e)))
      await pg.goto("http://127.0.0.1:8770/index.html");await asyncio.sleep(1)
      who={"d":"Aisu","m":"Basu"}[n]
      await pg.click(f'#siNames [data-n="{who}"]');await asyncio.sleep(.6);await pg.fill("#siCode","testcode1")
      if await pg.is_visible("#siConf"): await pg.fill("#siConf","testcode1")
      await pg.click("#siGo");await asyncio.sleep(2)
      await pg.evaluate("window.scrollTo(0,0)")
      st=lambda:pg.evaluate("({pos:__deck.pos,rate:__deck.rate,playing:__deck.playing,loaded:__deck.loaded,failed:__deck.failed})")
      print(n,"before:",await st())
      box=await pg.locator("#deckHit").bounding_box();cx=box["x"]+box["width"]/2;cy=box["y"]+box["height"]/2;R=box["width"]/2*0.7
      await pg.mouse.click(cx+R*0.5,cy);await asyncio.sleep(2.5)
      s1=await st();print(n,"after tap play 2.5s:",s1)
      # forward scratch: drag clockwise quickly ~ 2 turns
      p0=await st()
      await pg.mouse.move(cx+R,cy);await pg.mouse.down()
      for i in range(1,41):
        a=i*math.pi*4/40;await pg.mouse.move(cx+R*math.cos(a),cy+R*math.sin(a));await asyncio.sleep(0.012)
      mid=await st()
      for i in range(40,0,-1):
        a=(i-1)*math.pi*4/40;await pg.mouse.move(cx+R*math.cos(a),cy+R*math.sin(a));await asyncio.sleep(0.012)
      back=await st();await pg.mouse.up();await asyncio.sleep(1)
      end=await st()
      print(n,f"scratch fwd: {p0['pos']:.2f}->{mid['pos']:.2f} | back: ->{back['pos']:.2f} | after release rate {end['rate']:.2f}")
      await pg.add_style_tag(content=".np,.hint{}")
      await pg.locator("#deck").screenshot(path=f"shots/deck_{n}.png")
      await pg.click("#npBtn");await asyncio.sleep(1.2);print(n,"after pause:",await st())
      print(n,"errors",errs)
    await b.close()
asyncio.run(main())
