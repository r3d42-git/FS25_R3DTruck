-- Only this truck's engine block changes. Other specializations continue
-- reading the shared lights, horn and cab sounds from the base file.
R3DTruckSound = {}

function R3DTruckSound.prerequisitesPresent(specializations)
    return SpecializationUtil.hasSpecialization(Motorized, specializations)
end

function R3DTruckSound.registerOverwrittenFunctions(vehicleType)
    SpecializationUtil.registerOverwrittenFunction(vehicleType, "loadSounds", R3DTruckSound.loadSounds)
end

function R3DTruckSound.registerEventListeners(vehicleType)
    SpecializationUtil.registerEventListener(vehicleType, "onPostLoad", R3DTruckSound)
end

function R3DTruckSound:loadSounds(superFunc, xmlFile, baseKey)
    if not self.isClient or self.configurations.design4 ~= 2 or baseKey ~= "vehicle.motorized.sounds" then
        return superFunc(self, xmlFile, baseKey)
    end

    local path = Utils.getFilename("sounds/MBV10.xml", self.baseDirectory)
    local profile = XMLFile.load("r3dTruckV10", path, Vehicle.xmlSchemaSounds)
    if profile == nil then
        Logging.warning("R3D-truck: could not load %s, using Cummins 855", path)
        return superFunc(self, xmlFile, baseKey)
    end

    -- SoundManager reads externalSoundsFile synchronously. Do not change
    -- the shared vehicle XML or append a second set of motor loops.
    local previous = self.externalSoundsFile
    self.externalSoundsFile = profile
    superFunc(self, xmlFile, baseKey)
    self.externalSoundsFile = previous
    profile:delete()
    self.r3dV10Loaded = true
end

function R3DTruckSound:onPostLoad()
    -- Motorized reads the stock duration after loading its samples.
    if self.configurations.design4 == 2 and (self.r3dV10Loaded or not self.isClient) then
        self.spec_motorized.motorStartDuration = 2950
    end
end
