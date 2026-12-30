-- Simulate the GIANTS attachment callbacks on the packed PTO specialization.
local high, low = assert(tonumber(arg[2])), assert(tonumber(arg[3]))
local events = {}
PowerTakeOffs = {}
SpecializationUtil = {
    hasSpecialization = function(wanted, specs) return wanted == specs[1] end,
    registerEventListener = function(target, name, spec) target[name] = assert(spec[name]) end
}
dofile(arg[1])
assert(R3DTruckPto.prerequisitesPresent({PowerTakeOffs}))
assert(not R3DTruckPto.prerequisitesPresent({}))
R3DTruckPto.registerEventListeners(events)

local mount = {y=high}
local output = {outputNode="ptoBack", ptoName="DEFAULT_PTO"}
function getName(node) return node end
function getParent(node) assert(node == "ptoBack") return mount end
function getTranslation(node) return 0, node.y, -1.49 end
function setTranslation(node,x,y,z)
    assert(node == mount and x == 0 and z == -1.49)
    node.y = y
end
function localToLocal(joint,node) return 0, joint.y - node.y, 0 end
local truck = {}
function truck:getOutputPowerTakeOffsByJointDescIndex(index)
    assert(index == 2 or index == 3)
    return {output}
end
function truck:getAttacherJointByJointDescIndex(index)
    assert(index == self.index)
    return {jointTransform={y=self.height}}
end
local function attach(index, height, above, expected, saved)
    truck.index, truck.height = index, height
    local input, tool = nil, {}
    if above ~= nil then
        input = {aboveAttacher=above}
        function tool:getInputPowerTakeOffsByJointDescIndexAndName(i,name)
            assert(i == 1 and name == output.ptoName)
            return {input}
        end
    end
    events.onPreAttachImplement(truck,tool,1,index,saved)
    if input then assert(mount.y == expected) end
    output.connectedInput = input
    events.onPostAttachImplement(truck,tool,1,index,saved)
    assert(mount.y == expected)
    events.onPreDetachImplement(truck,{jointDescIndex=index})
    output.connectedInput = nil
    assert(mount.y == high)
end
for _, saved in ipairs({false,true}) do
    attach(2,.92,false,low,saved)
    attach(3,.77,true,high,saved)
    attach(2,.60,true,high,saved)
    attach(2,.95,nil,low,saved)
    attach(3,.68,nil,high,saved)
    attach(1,1.2,nil,high,saved)
end
function truck:getOutputPowerTakeOffsByJointDescIndex() return {} end
attach(2,.95,nil,high,false)
