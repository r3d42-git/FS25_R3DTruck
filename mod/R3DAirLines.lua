-- Local display only. ConnectionHoses owns the sockets, adapters and coupling.
R3DAirLines = {}

function R3DAirLines.prerequisitesPresent(specializations)
    return SpecializationUtil.hasSpecialization(ConnectionHoses, specializations)
end

function R3DAirLines.registerEventListeners(vehicleType)
    for _, event in ipairs({"onLoadFinished", "onUpdateInterpolation", "onUpdateEnd",
                            "onPreDetachImplement", "onDelete"}) do
        SpecializationUtil.registerEventListener(vehicleType, event, R3DAirLines)
    end
end

function R3DAirLines:onLoadFinished()
    if not self.isClient or self.spec_connectionHoses == nil then return end
    local root = self.components[1].node
    local coils = {}
    for i = 0, getNumOfChildren(root)-1 do
        local id = getChildAt(root, i)
        coils[getName(id)] = id
    end
    self.r3dLines = {}
    for _, target in ipairs(self.spec_connectionHoses.targetNodes) do
        local name = getName(target.node)
        if name == "airRed" or name == "airYellow" then
            local coil = coils[name.."_coil"]
            if coil ~= nil and getNumOfChildren(coil) == 10 then
                local parts = {}
                for i=1,10 do parts[i] = getChildAt(coil,i-1) end
                table.insert(self.r3dLines, {target=target, node=coil, root=root, parts=parts, truck=self})
            end
        end
    end
end

local function release(self, line)
    local source = line.source
    if source == nil then return end
    if entityExists(line.node) then setVisibility(line.node, false) end
    -- Without an adapter GIANTS hides the tube itself on disconnect. Never
    -- switch that parked tube back on. With an adapter only its parent hides.
    if entityExists(line.tube) and source.hoseNode == line.tube and
        (source.visibilityNode ~= line.tube or source.connectedObject == self) then
        setVisibility(line.tube, true)
    end
    line.source, line.tube, line.motion = nil, nil, nil
end

local function findSource(self, target)
    local trailer = target.connectedObject
    local spec = trailer and trailer.spec_connectionHoses
    if spec == nil then return end
    for _, source in ipairs(spec.hoseNodes) do
        if source.targetHose == target and source.connectedObject == self and
           source.hoseNode and source.targetNode and entityExists(source.hoseNode) and
           entityExists(source.targetNode) then
            return source
        end
    end
end

-- Damped sway in truck space. Drive it with movement of the trailer plug
-- relative to the cab and changes of chassis velocity, never absolute speed.
local function sway(line, dt, x,y,z)
    local vx,vy,vz = 0,0,0
    if line.truck.isAddedToPhysics and getLocalLinearVelocity ~= nil then
        vx,vy,vz = getLocalLinearVelocity(line.root)
    end
    local s = line.motion
    if s == nil or dt > 150 then
        line.motion = {x=x,y=y,z=z, vx=vx,vy=vy,vz=vz, u=0,v=0,w=0, du=0,dv=0,dw=0}
        return 0,0,0
    end
    local t = dt*.001
    local c,b = math.cos(12*t),math.sin(12*t)/12
    local decay = math.exp(-6*t)
    local function step(offset,rate,delta,dv)
        offset = offset - .32*delta
        rate = rate - .38*dv
        -- Exact solution of a damped oscillator, independent of frame rate.
        local pos = decay*(offset*(c+6*b)+rate*b)
        local vel = decay*(rate*(c-6*b)-180*b*offset)
        return math.max(-.075,math.min(.075,pos)),math.max(-1,math.min(1,vel))
    end
    s.u,s.du = step(s.u,s.du,x-s.x,vx-s.vx)
    s.v,s.dv = step(s.v,s.dv,y-s.y,vy-s.vy)
    s.w,s.dw = step(s.w,s.dw,z-s.z,vz-s.vz)
    s.x,s.y,s.z,s.vx,s.vy,s.vz = x,y,z,vx,vy,vz
    return s.u,s.v,s.w
end

local function span(part,x,y,z,a,b,c,length)
    local dx,dy,dz = a-x,b-y,c-z
    local d = math.sqrt(dx*dx+dy*dy+dz*dz)
    if d < .008 or math.abs(dy) > .9999*d then return false end
    setTranslation(part,x,y,z)
    setDirection(part,dx/d,dy/d,dz/d,0,1,0)
    setScale(part,1,1,d/length)
    return true
end

local function flex(line,dt,distance,x,y,z,a,b,c)
    local trailer = line.target.connectedObject
    local body = trailer.components and trailer.components[1]
    local fx,fy,fz = localDirectionToLocal(body and body.node or line.tube,line.root,0,0,1)
    local u,v,w = sway(line,dt,a,b,c)
    local lead = math.min(.225,.125*distance)
    local sx,sy,sz = x,y-.21*lead,z-lead
    local ex,ey,ez = a+lead*fx,b+lead*fy,c+lead*fz
    -- If the cab is beside the trailer, bow around its front corner.
    -- Only the interior moves. Both strain reliefs stay on their fittings.
    local bend = .88*math.max(0,(ex-sx)*fx+(ey-sy)*fy+(ez-sz)*fz)
    local sag = math.max(.036,math.min(.17,.095-.090*(distance-1.25)))
    -- Ease the coil into the straight end pieces. Horizontal tangents aim
    -- aft at the truck and back along the trailer axis at the other end.
    local length = math.sqrt((ex-sx)^2+(ez-sz)^2)
    local guide = .62*math.max(0,math.min(1,2.4*fz))
    local px,py,pz = sx,sy,sz
    if not span(line.parts[1],x,y,z,sx,sy,sz,.15625) then return false end
    for i=1,8 do
        local t = i/8
        local weight = 4*t*(1-t)
        local start,finish = guide*t*(1-t)^2,guide*t*t*(1-t)
        local along = t-start+finish
        local nx = sx+(ex-sx)*along+length*fx*finish+weight*(u+bend*fx)
        local ny = sy+(ey-sy)*t+weight*(v-sag+bend*fy)
        local nz = sz+(ez-sz)*along+length*(fz*finish-start)+weight*(w+bend*fz)
        -- The shared pivot is the bottom of the turn, not its centre.
        if i < 8 then ny = ny-.052 end
        if not span(line.parts[i+1],px,py,pz,nx,ny,nz,.1171875) then return false end
        px,py,pz = nx,ny,nz
    end
    return span(line.parts[10],ex,ey,ez,a,b,c,.15625)
end

local function update(self, line, dt)
    local source = findSource(self, line.target)
    if line.source and (not source or line.source ~= source or line.tube ~= source.hoseNode) then
        release(self, line)
    end
    if source == nil then return end
    if source.visibilityNode and source.visibilityNode ~= source.hoseNode and
       not getVisibility(source.visibilityNode) then
        release(self, line)
        return
    end
    local x,y,z = localToLocal(source.targetNode, line.root, 0,0,0)
    local a,b,c = localToLocal(source.hoseNode, line.root, 0,0,0)
    local dx,dy,dz = a-x,b-y,c-z
    local distance = math.sqrt(dx*dx+dy*dy+dz*dz)
    -- Fall back to the original for unusual hose lengths and vertical runs.
    if distance < .45 or distance > 2.95 or math.abs(dy) > .98*distance then
        release(self, line)
        return
    end
    if line.source == nil then
        if not getVisibility(source.hoseNode) then return end
        line.source, line.tube = source, source.hoseNode
    end
    if not flex(line,dt,distance,x,y,z,a,b,c) then
        release(self,line)
        return
    end
    setVisibility(line.node, true)
    setVisibility(line.tube, false)
end

-- Match ConnectionHoses: interpolate while driving, then settle once before sleep.
function R3DAirLines:onUpdateInterpolation(dt)
    if self.r3dLines == nil then return end
    for _, line in ipairs(self.r3dLines) do update(self, line,dt or 0) end
end

function R3DAirLines:onUpdateEnd()
    if self.r3dLines == nil then return end
    for _, line in ipairs(self.r3dLines) do line.motion = nil end
    R3DAirLines.onUpdateInterpolation(self,0)
end

function R3DAirLines:onPreDetachImplement()
    if self.r3dLines == nil then return end
    for _, line in ipairs(self.r3dLines) do release(self, line) end
end

function R3DAirLines:onDelete()
    R3DAirLines.onPreDetachImplement(self)
    self.r3dLines = nil
end
