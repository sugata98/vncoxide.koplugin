-- Kobo Articles. One mDNS question for a known .local host, then verify a
-- paired response. The last IP and home broadcast are bounded fallbacks.
local ffi = require("ffi")
local socket = require("socket")
local logger = require("logger")
local D = {}
local crypto
local function hmac(key, msg)
    if not crypto then
        ffi.cdef[[
          const void *kar_sha256(void) __asm__("EVP_sha256");
          unsigned char *kar_mac(const void *,const void *,int,const unsigned char *,size_t,
                                 unsigned char *,unsigned int *) __asm__("HMAC");
        ]]
        crypto = ffi.load("./libs/libcrypto.so.57")
    end
    local out = ffi.new("unsigned char[32]")
    assert(crypto.kar_mac(crypto.kar_sha256(), key, #key, msg, #msg, out, nil) ~= nil)
    return ffi.string(out,32)
end
local function read(path,n)
    local f = assert(io.open(path,"rb"))
    local b = f:read(n)
    f:close()
    return b
end
local function home(ip)
    local n=tonumber((ip or ""):match("^192%.168%.1%.(%d+)$"))
    return n and n>1 and n<255
end
local function ip4(buf,i)
    if i+3>#buf then return end
    return string.format("%d.%d.%d.%d",buf:byte(i,i+3))
end
local function short(s,i)
    local a,b=s:byte(i,i+1)
    if b then return a*256+b end
end
local function dnsname(s,i)
    local fields,after={},nil
    for _=1,32 do
        local n=s:byte(i)
        if not n then return end
        if n==0 then return table.concat(fields,"."):lower(),after or i+1 end
        if n>=192 then
            local b=s:byte(i+1)
            if not b then return end
            after=after or i+2
            local j=(n-192)*256+b+1
            if j>=i then return end
            i=j
        elseif n>63 or i+n>#s then return
        else fields[#fields+1]=s:sub(i+1,i+n); i=i+n+1 end
    end
end
local function answer(s,host)
    if #s<12 or s:byte(3)<128 or s:byte(4)%16~=0 then return end
    local q,n=short(s,5),short(s,7)
    if q>8 or n>96 then return end
    local i=13
    for _=1,q do
        local _,j=dnsname(s,i)
        if not j then return end
        i=j+4
    end
    for _=1,n do
        local name,j=dnsname(s,i)
        if not j or j+9>#s then return end
        local size=short(s,j+8)
        if name==host and short(s,j)==1 and short(s,j+2)%32768==1 and size==4
            and s:sub(j+4,j+7)~="\0\0\0\0" then
            local ip=ip4(s,j+10)
            if home(ip) then return ip end
        end
        i=j+10+size
    end
end
D.answer=answer
function D.new(host)
    host=host:lower()
    local key=read("./settings/kobo-articles.key",32)
    local nonce=read("/dev/urandom",16)
    assert(key and #key==32 and nonce and #nonce==16,"Missing pairing data")
    local packets={}
    for _,m in ipairs({"M","B","C"}) do
        local query="KAR1"..m..nonce
        packets[m]=query..hmac(key,query)
    end
    local name=host:gsub("([^.]+)%.?",function(l) return string.char(#l)..l end)
    local question=nonce:sub(1,2).."\0\0\0\1\0\0\0\0\0\0"..name.."\0\0\1\0\1"
    local u=assert((socket.udp4 or socket.udp)())
    u:settimeout(0)
    local ok,err=u:setsockname("*",0)
    if not ok then u:close();error(err) end
    u:setoption("broadcast",true)
    local tick=0
    local candidates={}
    local function send(ip,mode) u:sendto(packets[mode],ip,5901) end
    local function poll()
        tick=tick+1
        if tick==1 or tick==9 or tick==23 then
            u:sendto(question,"224.0.0.251",5353)
        end
        if tick==12 or tick==24 or tick==38 then
            u:sendto(packets.B,"192.168.1.255",5901)
            if home(D.last) then send(D.last,"C") end
        end
        for _=1,16 do
            local data,from,port=u:receivefrom(4096)
            if not data then break end
            if port==5353 then
                local ip=answer(data,host)
                if ip and ip==from then
                    candidates[ip]=true
                    send(ip,"M")
                end
            elseif port==5901 and #data==57 and home(from) and data:sub(1,4)=="KOK1"
                and data:sub(6,21)==nonce and ip4(data,22)==from
                and data:sub(26)==hmac(key,data:sub(1,25)) then
                local m=data:sub(5,5)
                if m=="B" or m=="C" or (m=="M" and candidates[from]) then
                    D.last=from
                    logger.info("vncoxide: verified Kobo Articles via",({M="mDNS",B="broadcast",C="cached address"})[m],from)
                    return from
                end
            end
        end
        if tick>=52 then return false end
    end
    return {poll=poll,close=function() u:close() end}
end
return D
