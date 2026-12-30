-- Simulate LS25 HUD layout, changing scale and drive state on a live instance.
g_currentModDirectory = "truck/"
dofile(arg[1])
local bg = {}
local meter = {speedBg=bg}
local hud = {speedMeter=meter}
g_currentMission = {hud=hud}
g_gui = {getIsGuiVisible=function(self) return self.open end}
function meter:scalePixelToScreenVector(size)
    return size[1]*self.scale/self.w,size[2]*self.scale/self.h
end
local v = setmetatable({isClient=true,active=true,running=true,spec_motorized={motor={}},
                         r3dTruckDrive={}}, {__index=R3DTruckHud})
function v:getIsActiveForInput(ignore) assert(ignore) return self.active end
function v:getIsMotorStarted() return self.running end
local draws,created,deleted = 0,0,0
GuiUtils = {getUVs=function(t,size)
    assert(size[1]==2048 and size[2]==1024)
    assert(t[1]>=0 and t[2]>=0 and t[1]+t[3]<=2048 and t[2]+t[4]<=1024)
    return t
end}
Overlay = {}
function Overlay.new(file,x,y,w,h)
    assert(file=="truck/r3dTruckHud.dds")
    created=created+1
    return {setPosition=function(_,a,b) x,y=a,b end,setDimension=function(_,a,b) w,h=a,b end,
        setUVs=function(self,t) self.tile=t end,delete=function() deleted=deleted+1 end,
        render=function(self)
            assert(x>=0 and y>=0 and x+w<=1 and y+h<=1)
            draws=draws+1
            self.x,self.y,self.w,self.h=x,y,w,h
        end}
end
local function close(a,b) assert(math.abs(a-b)<.00001,tostring(a).." vs "..tostring(b)) end
local function test(scale,frame)
    local n=draws
    v.spec_motorized.motor.lastTurboScale=scale
    v:onDraw()
    local d=v.r3dTruckHud
    assert(draws==n+2 and d.frame==frame)
    local p,needle=d.panel,d.needle
    assert(p.tile[1]==0 and p.tile[2]==(v.r3dTruckDrive.awd and 512 or 0))
    assert(p.tile[3]==400 and p.tile[4]==510)
    assert(needle.tile[1]==512+128*(frame%12) and needle.tile[2]==128*math.floor(frame/12))
    assert(needle.tile[3]==128 and needle.tile[4]==128)
    local ux,uy=p.w/160,p.h/204
    close(ux*meter.w,uy*meter.h)
    close((p.x+260*ux-bg.x)*meter.w,117*meter.scale)
    close((bg.y+bg.height-p.y-102*uy)*meter.h,116.25*meter.scale)
    close(needle.x+needle.w/2,p.x+60*ux)
    close(needle.y+needle.h/2,p.y+144*uy)
    close(needle.w*meter.w,needle.h*meter.h)
end

v:onLoad()
v:onDraw()
assert(created==0)
local layouts=0
for _,size in ipairs({{1280,720},{1920,1080},{2560,1440},{3440,1440},{3840,2160},{1440,1080}}) do
    for _,zoom in ipairs({.75,1,1.25,1.5,2}) do
        meter.w,meter.h=size[1],size[2]
        meter.scale=meter.h/1080*zoom
        bg.width,bg.height=meter:scalePixelToScreenVector({234,234})
        bg.x,bg.y=1-350*meter.scale/meter.w,14*meter.scale/meter.h
        for _,awd in ipairs({false,true}) do
            v.r3dTruckDrive.awd=awd
            for i=0,90 do test(i/90,i) end
            test(-.01,0) test(1.05,90) test(0/0,0) test(nil,0)
            v.running=false test(.9,0) v.running=true
        end
        layouts=layouts+1
    end
end
local count=draws
v.active=false v:onDraw() v.active=true
bg.visible=false v:onDraw() bg.visible=true
meter.isVisible=false v:onDraw() meter.isVisible=true
hud.isVisible=false v:onDraw() hud.isVisible=true
g_gui.open=true v:onDraw() g_gui.open=false
bg.x=0 v:onDraw()
assert(draws==count and created==2)
v:onDelete() v:onDelete()
assert(deleted==2)
print(layouts)
