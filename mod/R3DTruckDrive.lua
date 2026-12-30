-- Automatic rear-wheel drive with front axle engagement for the R3D truck.
R3DTruckDrive = {}

local LOAD_ON, LOAD_OFF = .90, .75
local SLIP_ON, SLIP_OFF = .10, .08
local ON_MS, OFF_MS = 2500, 5000

function R3DTruckDrive.prerequisitesPresent(specializations)
    return SpecializationUtil.hasSpecialization(Motorized, specializations)
        and SpecializationUtil.hasSpecialization(Wheels, specializations)
end

function R3DTruckDrive.registerEventListeners(vehicleType)
    SpecializationUtil.registerEventListener(vehicleType, "onLoad", R3DTruckDrive)
    SpecializationUtil.registerEventListener(vehicleType, "onUpdate", R3DTruckDrive)
    SpecializationUtil.registerEventListener(vehicleType, "onStopMotor", R3DTruckDrive)
end

function R3DTruckDrive.registerOverwrittenFunctions(vehicleType)
    SpecializationUtil.registerOverwrittenFunction(vehicleType, "addToPhysics", R3DTruckDrive.addToPhysics)
    SpecializationUtil.registerOverwrittenFunction(vehicleType, "removeFromPhysics", R3DTruckDrive.removeFromPhysics)
end

function R3DTruckDrive:onLoad()
    local missionInfo = g_currentMission and g_currentMission.missionDynamicInfo
    if self.isServer and missionInfo and not missionInfo.isMultiplayer then
        self.r3dTruckDrive = {requestedAwd = false, delay = 0}
    end
end

local function getWheel(self, index)
    local wheel = self:getWheelFromWheelIndex(index)
    local physics = wheel and wheel.physics
    -- WheelPhysics sets wheelShape to zero before creation and after removal.
    if physics and wheel.node and wheel.node ~= 0 and physics.wheelShape and physics.wheelShape > 0 then
        return wheel
    end
end

local function matches(diff, first, second, wheels)
    return diff ~= nil and diff.diffIndex1 == first and diff.diffIndex2 == second
        and diff.diffIndex1IsWheel == wheels and diff.diffIndex2IsWheel == wheels
        and type(diff.torqueRatio) == "number" and type(diff.maxSpeedRatio) == "number"
end

local function tractionSlip(wheel, groundSpeed)
    local physics = wheel.physics
    if not physics.hasGroundContact then return 0 end
    local speed = math.abs(getWheelShapeAxleSpeed(wheel.node, physics.wheelShape)) * physics.radius
    if speed <= math.max(.25, groundSpeed) then return 0 end
    local longitudinal = getWheelShapeSlip(wheel.node, physics.wheelShape)
    return math.abs(longitudinal)
end

local function automatic(drive, dt, load, slip)
    if drive.requestedAwd then
        drive.delay = load < LOAD_OFF and slip < SLIP_OFF and drive.delay + dt or 0
        return drive.delay < OFF_MS
    end
    drive.delay = load > LOAD_ON and drive.delay + dt or 0
    return slip > SLIP_ON or drive.delay >= ON_MS
end

local function addAxle(node, left, right, diff)
    addDifferential(node, left.physics.wheelShape, true, right.physics.wheelShape, true,
        diff.torqueRatio, diff.maxSpeedRatio)
end

local function updateDrive(self, dt)
    local drive = self.r3dTruckDrive
    if drive == nil then return end
    local spec = self.spec_motorized
    local node = spec and spec.motorizedNode
    local diffs = spec and spec.differentials
    -- Leave unexpected differential configurations to their owner.
    if not self.isAddedToPhysics or not node or node == 0 or spec.motor == nil
        or diffs == nil or #diffs ~= 3
        or not matches(diffs[1], 1, 2, true) or not matches(diffs[2], 3, 4, true)
        or not matches(diffs[3], 0, 1, false) then
        drive.awd, drive.delay = nil, 0
        return
    end

    local fl, fr = getWheel(self, 1), getWheel(self, 2)
    local rl, rr = getWheel(self, 3), getWheel(self, 4)
    if not (fl and fr and rl and rr) then
        drive.awd, drive.delay = nil, 0
        return
    end

    local awd = drive.requestedAwd
    if not self:getIsMotorStarted() then
        awd, drive.delay = false, 0
    elseif dt > 0 then
        local groundSpeed = math.abs(self:getLastSpeed()) / 3.6
        local slip = math.max(tractionSlip(rl, groundSpeed), tractionSlip(rr, groundSpeed))
        awd = automatic(drive, dt, self:getMotorLoadPercentage(), slip)
    end
    if drive.awd == awd then return end

    removeAllDifferentials(node)
    if awd then addAxle(node, fl, fr, diffs[1]) end
    addAxle(node, rl, rr, diffs[2])
    if awd then
        addDifferential(node, 0, false, 1, false, diffs[3].torqueRatio, diffs[3].maxSpeedRatio)
    end
    self:updateMotorProperties()
    if awd ~= drive.requestedAwd then drive.delay = 0 end
    drive.awd, drive.requestedAwd = awd, awd
end

function R3DTruckDrive:addToPhysics(superFunc, ...)
    local result = superFunc(self, ...)
    local drive = self.r3dTruckDrive
    if result and drive ~= nil then
        -- Motorized reinstalls the XML graph before returning from insertion.
        drive.awd, drive.delay = nil, 0
        updateDrive(self, 0)
    end
    return result
end

function R3DTruckDrive:removeFromPhysics(superFunc, ...)
    local result = superFunc(self, ...)
    local drive = self.r3dTruckDrive
    if drive ~= nil then
        drive.awd, drive.delay = nil, 0
    end
    return result
end

function R3DTruckDrive:onStopMotor()
    -- Motorized animates the cap during cranking and running. Seat it
    -- on its rim even if the engine was stopped at full throttle.
    if self.isClient and self.spec_motorized.exhaustFlaps then
        for _, flap in ipairs(self.spec_motorized.exhaustFlaps) do
            setRotation(flap.node, 0, 0, 0)
        end
    end
    local drive = self.r3dTruckDrive
    if drive ~= nil then
        drive.requestedAwd, drive.delay = false, 0
        updateDrive(self, 0)
    end
end

function R3DTruckDrive:onUpdate(dt)
    updateDrive(self, dt)
end
