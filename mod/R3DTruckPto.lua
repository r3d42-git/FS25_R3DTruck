-- Only position the sliding gearbox. The game's PowerTakeOffs specialization
-- couples the shaft, drives its animation and operates the dust cover.
R3DTruckPto = {}

function R3DTruckPto.prerequisitesPresent(specializations)
    return SpecializationUtil.hasSpecialization(PowerTakeOffs, specializations)
end

function R3DTruckPto.registerEventListeners(vehicleType)
    for _, event in ipairs({"onPreAttachImplement", "onPostAttachImplement", "onPreDetachImplement"}) do
        SpecializationUtil.registerEventListener(vehicleType, event, R3DTruckPto)
    end
end

local function rearOutput(self, index)
    if index ~= 2 and index ~= 3 then return end
    local outputs = self:getOutputPowerTakeOffsByJointDescIndex(index)
    local output = outputs and outputs[1]
    if output and output.outputNode and getName(output.outputNode) == "ptoBack" then
        return output
    end
end

local function position(output, lower)
    local mount = getParent(output.outputNode)
    local x, _, z = getTranslation(mount)
    setTranslation(mount, x, lower and 0.615 or 1.010, z)
end

function R3DTruckPto:onPreAttachImplement(tool, inputIndex, index)
    local output = rearOutput(self, index)
    if not output then return end
    local inputs = tool.getInputPowerTakeOffsByJointDescIndexAndName and
        tool:getInputPowerTakeOffsByJointDescIndexAndName(inputIndex, output.ptoName)
    local input = inputs and inputs[1]
    position(output, input and input.aboveAttacher == false)
end

function R3DTruckPto:onPostAttachImplement(tool, inputIndex, index)
    -- Clear a high pin hitch when there is no driven shaft.
    local output = rearOutput(self, index)
    if not output or output.connectedInput then return end
    local joint = self:getAttacherJointByJointDescIndex(index)
    local _, height = localToLocal(joint.jointTransform, getParent(output.outputNode), 0, 0, 0)
    if height > -0.15 then position(output, true) end
end

function R3DTruckPto:onPreDetachImplement(implement)
    local output = rearOutput(self, implement.jointDescIndex)
    if output then position(output, false) end
end
