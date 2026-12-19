from lupa.lua51 import LuaRuntime
from pathlib import Path
lua=LuaRuntime()
base=Path('vncoxide')
for f in base.glob('*.lua'):
 lua.execute('assert(loadstring(...))',f.read_text())
def part(f,start,end):
 s=(base/(f+'.lua')).read_text()
 a=s.index(start)
 return s[a:s.index(end,a)]
lua.execute('''
ViewerApp={_cancel_scroll_flash=function() end}; Session={}; Protocol={}; logger={info=function() end}
Keyboard={stop_repeat=function() end}; Encodings={EXT_DESKTOP_SIZE=-308}
function check_framebuffer() end
'''+part('app','function ViewerApp:_reading_release','function ViewerApp:onCloseWidget')+part('app','function ViewerApp:onSuspend','--[[--')+part('session','function Session:request_desktop_size','--- @tparam number x')+part('protocol','function Protocol:_rect','function Protocol:request_update')+'''
local state="connected"
local name="Kobo Articles"
local starts,stops=0,0
local a=setmetatable({_end_pointer_action=function() end,session={
send_key=function() end,get_profile=function() return {name=name} end,get_state=function() return state end,
is_connected=function() return state=="connected" end,set_keep_wifi=function() end,
hangup=function() stops=stops+1; state="disconnected" end},
reconnect={is_running=function() return false end,start=function(_,o) assert(o.auto); starts=starts+1 end}}, {__index=ViewerApp})
a:onSuspend();assert(state=="disconnected");a:onResume();assert(starts==1 and stops==1)
state="connected";a:onResume();assert(starts==2 and stops==2)
name="mac";state="connected";a:onSuspend();a:onResume();assert(starts==2 and state=="connected")
local sent=0
local p=setmetatable({width=1264,height=1680,ext_desktop=true,request_desktop_size=function() sent=sent+1;return true end},{__index=Protocol})
local s=setmetatable({proto=p,_live=function() return true end,_flush_now=function() end},{__index=Session})
p._fire=function(_,ev) if ev=="on_ext_desktop" then s:_push_desktop_size() end end
local function reply(status)
 local fields={1,status,1680,1264}
 p:_rect({u16=function() return table.remove(fields,1) end,s32=function() return -308 end,u8=function() return 0 end,bytes=function() end})
end
s:request_desktop_size(1680,1264)
for i=1,2000 do reply(1);s:request_desktop_size(1680,1264) end
assert(sent==1 and p.width==1264)
s:request_desktop_size(1264,1680);s:request_desktop_size(1680,1264);reply(0)
assert(sent==2 and p.width==1680)
''')
print('Lua 5.1 syntax and mock wake, profile isolation, 2000 refusals, reorientation passed')
lua.execute('''
Geom={new=function(_,g) return g end};local q,refresh,full={},0,0
UIManager={scheduleIn=function(_,t,fn) q[#q+1]=fn end, unschedule=function() end,
setDirty=function(_,w,mode) if mode=="full" then refresh=refresh+1 end end}
'''+part('app','function ViewerApp:_reading_repaint','function ViewerApp:_reading_release')+'''
local modal=false
local a=setmetatable({_modal_above=function() return modal end},{__index=ViewerApp})
a.dimen={w=1264,h=1680};a.session={app=a,attached=true,is_connected=function() return true end,request_full_update=function() full=full+1 end, workers={}}
local function run() table.remove(q,1)() end
a:_reading_repaint();a:_reading_repaint();run();run()
assert(full==1 and refresh==0)
a.session.workers.canvas_geom="ready";modal=true;run();modal=false;run()
assert(refresh==1 and #q==0)
a:_reading_repaint();a.session.attached=false;run();assert(refresh==1)
a.session.attached=true;modal=true;a:_reading_repaint();for i=1,4 do run() end
assert(refresh==1 and #q==0 and a._needs_flash)
local self_ref={_reading_full=true,remote={get_size=function() return 1264,1680 end,mark_dirty=function() end}}
local Util={timing_enabled=function() return false end,add_rect=function(t,r) return {r} end}
local callbacks={
'''+part('session','            on_update_start = function()','            on_ext_desktop = function()')+'''
}
callbacks.on_update_start();callbacks.on_update_done();assert(self_ref._reading_full)
callbacks.on_update_start();callbacks.on_rect(0,300,100,20);self_ref.dirty=nil;callbacks.on_rect(400,400,10,10);callbacks.on_update_done()
assert(self_ref.dirty[1].w==1264 and self_ref.dirty[1].h==1680 and not self_ref._reading_full)
callbacks.on_update_start();callbacks.on_rect(400,400,10,10);callbacks.on_update_done();assert(self_ref.dirty[1].w==10)
''')
print("Passed empty, split and incremental frames, stale timer, modal delay, lost geometry and detached viewer")
lua.execute('''
local now=100
Session._now=function() return now end
'''+part('session','local reading_wifi_after','--- The remote plane')+'''
local off,retry=0,0
local net={disableWifi=function(_,cb,interactive) assert(not interactive);off=off+1 end,isWifiOn=function() return true end}
local s=setmetatable({_net=function() return net end,profile={name="Kobo Articles"},plugin={sessions={}},
_teardown_connection=function(self) self._phase=nil end,_reading_wait_wifi=function(self,n,t,k) assert(n==net and t==2 and k);retry=retry+1 end,
_attempt=1,state="connecting",_phase="dial"}, {__index=Session})
s.plugin.sessions.other={state="connected"};assert(not s:_reading_recover())
s.plugin.sessions.other=nil;s.profile.name="mac";assert(not s:_reading_recover())
s.profile.name="Kobo Articles";s._phase="handshake";assert(not s:_reading_recover())
s._phase="dial";assert(s:_reading_recover());assert(off==1 and retry==1)
s._phase="dial";s._reading_retried=false;assert(not s:_reading_recover())
now=500;s._reading_retried=true;assert(not s:_reading_recover())
''')
print("Passed bounded retry, cooldown, profile, concurrent session and handshake isolation")
lua.execute('''
local now=100
Session._now=function() return now end
'''+part('session','local reading_wifi_after','--- The remote plane')+part('session','function Session:_finish_connect','--[[--')+'''
local s=setmetatable({profile={name="Kobo Articles"},plugin={sessions={}},state="connecting",_phase="dial",_attempt=0,
_net=function() return {disableWifi=function() end,isWifiOn=function() return false end} end,
_teardown_connection=function() end,_reading_wait_wifi=function() end},{__index=Session})
assert(s:_reading_recover());assert(reading_wifi_after==160)
s:_finish_connect(false,"timeout");assert(reading_wifi_after==160)
now=110;s:_finish_connect(true);assert(reading_wifi_after==118)
now=120;s._reading_retried=false;assert(s:_reading_recover())
''')
print("Successful reconnect resets cooldown, failed attempts stay limited")
