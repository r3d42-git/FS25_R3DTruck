-- Exercise the specialization from the packed mod, including missing
-- design4 in an older save and two trucks with independent selections.
Motorized, Vehicle = {}, {xmlSchemaSounds = {}}
SpecializationUtil = {
    hasSpecialization = function(wanted, actual) return wanted == actual end,
    registerOverwrittenFunction = function(t, key, fn) t[key] = fn end,
    registerEventListener = function(t, key, owner) t[key] = owner[key] end
}
Utils = {getFilename = function(name, base) return base .. name end}
local loads, deletes, warnings, fail = 0, 0, 0, false
Logging = {warning = function() warnings = warnings + 1 end}
XMLFile = {load = function(_, path, schema)
    assert(path == "truck/sounds/MBV10.xml" and schema == Vehicle.xmlSchemaSounds)
    if fail then return nil end
    loads = loads + 1
    return {handle = "v10", delete = function() deletes = deletes + 1 end}
end}

dofile(arg[1])
local t = {}
assert(R3DTruckSound.prerequisitesPresent(Motorized))
R3DTruckSound.registerOverwrittenFunctions(t)
R3DTruckSound.registerEventListeners(t)
local original = {handle = "cummins855"}
local function test(choice, motor, client, expectV10)
    local truck = {configurations = {design4 = choice, motor = motor}, isClient = client,
                   baseDirectory = "truck/", externalSoundsFile = original,
                   spec_motorized = {motorStartDuration = 1807}}
    local calls = 0
    local function load(self, xml, key)
        calls = calls + 1
        assert(self == truck and xml == "vehicle.xml")
        local v10 = client and expectV10 and key == "vehicle.motorized.sounds"
        assert(self.externalSoundsFile.handle == (v10 and "v10" or "cummins855"))
    end
    t.loadSounds(truck, load, "vehicle.xml", "vehicle.motorized.sounds")
    assert(truck.externalSoundsFile == original)
    t.loadSounds(truck, load, "vehicle.xml", "vehicle.motorized.motorConfigurations.motorConfiguration(" .. (motor-1) .. ").sounds")
    t.onPostLoad(truck)
    assert(truck.spec_motorized.motorStartDuration == (expectV10 and 2950 or 1807))
    assert(calls == 2 and truck.externalSoundsFile == original and loads == deletes)
end
for motor = 1, 3 do
    test(nil, motor, true, false)
    test(2, motor, true, true)
    test(1, motor, true, false)
    test(2, motor, false, true)
end
fail = true
test(2, 1, true, false)
assert(loads == 3 and warnings == 1)
