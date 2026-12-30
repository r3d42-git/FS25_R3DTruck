-- Simulate the GIANTS callbacks with two independent truck instances.
dofile(arg[1])
local calls = 0
function getName(n) return n.name end
function getNumOfChildren(n) return #n end
function getChildAt(n, i) return n[i+1] end
function getRotation(n) return 0, 0, math.rad(n.angle) end
function getHasShaderParameter(n, k) return n.glass and k == "wipePass" end
function setShaderParameter(n, k, a, b, c, d, shared)
    assert(shared == false and n.glass)
    n[k] = {a,b,c,d}
    calls = calls + 1
end
local function near(a,b) assert(math.abs(a-b)<.00001, a.." vs "..b) end
local function truck()
    local glass = {name="Fahrerhaus_cabGlass",glass=true}
    local arm = {name="WischerLinks",angle=0}
    local root = {name="cab", arm, {name="glass",glass}}
    local v = {isClient=true,components={{node=root}},spec_wipers={lastRainScale=1}}
    R3DTruckWipe.onLoad(v)
    R3DTruckWipe.onPostUpdate(v,16)
    return v,glass,arm
end
local server = {isClient=false}
R3DTruckWipe.onLoad(server)
R3DTruckWipe.onPostUpdate(server,16)
assert(calls==0)
for _,time in ipairs({1,1/1.5}) do
    local v,a,f=truck()
    local other,still=truck()
    near(a.wipePass[2],0)
    local n=calls
    R3DTruckWipe.onPostUpdate(v,16)
    assert(calls==n)
    for _,sign in ipairs({1,-1}) do
        for i=1,100 do
            f.angle=sign==1 and -i or i-100
            R3DTruckWipe.onPostUpdate(v,time*10)
            near(a.wipePass[1],-f.angle/100)
            near(a.wipePass[2],sign*time)
            near(a.wipePass[3],sign==1 and 0 or time)
            near(a.wipePass[4],sign==1 and 10 or 0)
            near(a.wipeWeather[1],0)
        end
    end
    R3DTruckWipe.onPostUpdate(v,2000)
    near(a.wipeWeather[1],2)
    f.angle=-1/time
    R3DTruckWipe.onPostUpdate(v,10)
    near(a.wipePass[4],2)
    v.spec_wipers.lastRainScale=0
    R3DTruckWipe.onPostUpdate(v,1000)
    near(a.wipeWeather[1],0)
    near(a.wipeWeather[2],0)
    near(still.wipeWeather[1],10)
    near(still.wipePass[2],0)
end
print("Truck-Wischertest OK")
