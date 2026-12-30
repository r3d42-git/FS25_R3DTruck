-- Compact left-hand instrument on the LS25 speedometer. Local display only.
R3DTruckHud = {}
local file = g_currentModDirectory .. "r3dTruckHud.dds"
local atlas = {2048,1024}
local size = {160*.75,204*.75}
local function tile(x,y,w,h)
    return GuiUtils.getUVs({x,y,w,h},atlas)
end

function R3DTruckHud.prerequisitesPresent(specs)
    return SpecializationUtil.hasSpecialization(Motorized,specs)
end

function R3DTruckHud.registerEventListeners(vehicleType)
    for _,event in ipairs({"onLoad","onDraw","onDelete"}) do
        SpecializationUtil.registerEventListener(vehicleType,event,R3DTruckHud)
    end
end

function R3DTruckHud:onLoad()
    if self.isClient then self.r3dTruckHud = {} end
end

local function pressureFrame(self)
    if not self:getIsMotorStarted() then return 0 end
    -- VehicleMotor smooths turbo speed from RPM and load. The instrument
    -- maps that relative signal to a simulated 0..3 bar gauge pressure.
    local motor = self.spec_motorized.motor
    local scale = motor and motor.lastTurboScale
    if type(scale) ~= "number" or scale ~= scale then return 0 end
    return math.floor(math.max(0,math.min(1,scale))*90+.5)
end

function R3DTruckHud:onDraw()
    local d,drive = self.r3dTruckHud,self.r3dTruckDrive
    if not d or not drive or drive.awd == nil or not self:getIsActiveForInput(true) then return end
    local hud = g_currentMission.hud
    local meter = hud and hud.speedMeter
    local bg = meter and meter.speedBg
    if not bg or hud.isVisible == false or meter.isVisible == false or bg.visible == false
       or (hud.getIsVisible and not hud:getIsVisible())
       or (meter.getVisible and not meter:getVisible())
       or (g_gui and g_gui:getIsGuiVisible()) then return end

    local w,h = meter:scalePixelToScreenVector(size)
    if bg.width <= 0 or bg.height <= 0 or w <= 0 or h <= 0 then return end
    -- R3D-trac calibration: tach centre (156,155) from the top left of
    -- speedBg. In our artwork the same centre lies at (260,102).
    local ux,uy = w/160,h/204
    local x,y = bg.x-104*ux,bg.y+bg.height-257*uy
    if x < 0 or y < 0 or x+w > 1 or y+h > 1 then return end
    if d.x ~= x or d.y ~= y or d.w ~= w or d.h ~= h then
        local nx,ny = x+10*ux,y+94*uy
        if not d.panel then
            d.panel = Overlay.new(file,x,y,w,h)
            d.needle = Overlay.new(file,nx,ny,100*ux,100*uy)
        else
            d.panel:setPosition(x,y)
            d.panel:setDimension(w,h)
            d.needle:setPosition(nx,ny)
            d.needle:setDimension(100*ux,100*uy)
        end
        d.x,d.y,d.w,d.h = x,y,w,h
    end
    if d.awd ~= drive.awd then
        d.awd = drive.awd
        d.panel:setUVs(tile(0,d.awd and 512 or 0,400,510))
    end
    local frame = pressureFrame(self)
    if d.frame ~= frame then
        d.frame = frame
        d.needle:setUVs(tile(512+128*(frame%12),128*math.floor(frame/12),128,128))
    end
    d.panel:render()
    d.needle:render()
end

function R3DTruckHud:onDelete()
    local d = self.r3dTruckHud
    if d and d.panel then
        d.panel:delete()
        d.needle:delete()
    end
    self.r3dTruckHud = nil
end
