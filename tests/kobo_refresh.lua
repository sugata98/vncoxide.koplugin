local src=io.open("vncoxide/app.lua"):read("*a")
local function loadpart(a,b)
 local i=assert(src:find(a,1,true))
 assert(loadstring(src:sub(i,assert(src:find(b,i+1,true))-1)))()
end
local now,full,timers=0,0,{}
local noop=function() end
time={now=function() return now end,to_s=function(x) return x end}
UIManager={setDirty=function(_,a,t) if t=="full" then full=full+1 end end,
unschedule=function(_,f) timers[f]=nil end,scheduleIn=function(_,d,f) timers[f]=now+d end}
Geom={new=noop}
local a={settings={},canvas={x=0,y=0,w=100,h=100},remote={get_size=function() return 100,100 end},_modal_above=function(self) return self.modal end,
_end_stale_pointer_action=noop,send_pointer=noop,WHEEL_NOTCHES=3}
a.session={app=a,attached=true,get_profile=function() return {name='Kobo Articles'} end,is_connected=function() return true end,send_key=noop,note_input=noop}
ViewerApp=a
loadpart("function ViewerApp:on_framebuffer_dirty_canvas","-- Seconds of quiet")
loadpart("function ViewerApp:send_key(","--- Whether a one-finger")
loadpart("local WHEEL_MASK","--- Physical modifier")
local function animate(n,expected)
 for i=1,n do
 now=now+0.125
 a:on_framebuffer_dirty_canvas({{x=0,y=0,w=100,h=100}})
 for f,t in pairs(timers) do if now>=t then timers[f]=nil; f() end end
 end
 assert(full==expected,now.." got "..full)
end
animate(100,0)
a:scroll_wheel(1,2); animate(10,0)
a:scroll_wheel(1,2); animate(7,0)
a:scroll_wheel(-1,1); animate(7,0);animate(1,1)
for i=1,8 do a:send_key(0xff56,true);animate(4,1) end
animate(15,1);animate(1,2);animate(100,2)
a:send_key(0xff55,true);a:_cancel_scroll_flash();animate(10,2)
a.modal=true;a:send_key(0xff55,true);animate(10,2);a.modal=false
a.settings.scroll_refresh="manual";a:scroll_wheel(1,40);animate(100,2)
a.settings.scroll_refresh="light";a:send_key(0xff56,true);animate(8,2);a:send_key(0xff56,true);animate(8,3)
a.settings.scroll_refresh="frequent";a:scroll_wheel(1,2);animate(23,3);animate(1,4)
a:scroll_wheel(1,6);a.session.attached=false;animate(100,4)
print("8 Hz animation, taps, bursts, repeats, cancellation, cooldown, modal, detach and presets passed")
a.session.attached=true
BB={COLOR_BLACK='B',COLOR_WHITE='W'}
logger={warn=noop}
local seq=''
local mode
local fail=false
a.getSize=function() return {w=1264,h=1680} end
local bb={paintRect=function(_,x,y,w,h,c) assert(w==1264 and h==1680);seq=seq..c end}
local i=assert(src:find("function ViewerApp:paintTo",1,true))
assert(loadstring(src:sub(i,src:find("    local timing =",i,true)-1).."end"))()
UIManager.setDirty=function(_,app,m) mode=m end
UIManager.waitForVSync=function() seq=seq.."|" end
UIManager.forceRePaint=function()
 if mode=="full" then assert(not a._clear_color);seq=seq.."R"
 else a:paintTo(bb,0,0); if fail then error("test") end end
end
a:scroll_wheel(1,3);animate(8,4)
assert(seq=="|B|W|R|",seq)
seq="";a.settings.ink_cycle=false;a:_clear_ink(false);assert(seq=="" and mode=="full")
a:_clear_ink(true);assert(seq=="|B|W|R|")
fail=true;a:_clear_ink(true);assert(not a._clear_color and mode=="full")
print("Black, white, article, fences, disabled, manual override and paint failure passed")
