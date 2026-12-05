if game.PlaceId ~= __PLACE__ then error("not the filming place") end
local old = workspace:FindFirstChild("ITT_Scene"); if old then old:Destroy() end
local F = Instance.new("Folder"); F.Name = "ITT_Scene"
local O = Vector3.new(200, 0, 0)
local function C(r,g,b) return Color3.fromRGB(r,g,b) end
local function part(size, pos, col, mat, shape)
	local p = Instance.new("Part"); p.Anchored = true; p.CanCollide = false; p.Size = size; p.Position = O + pos
	p.Color = col; p.Material = mat or Enum.Material.SmoothPlastic; p.TopSurface = 0; p.BottomSurface = 0
	if shape then p.Shape = shape end
	p.Parent = F; return p
end
local M = Enum.Material
-- street runs along Z; hero walks toward -Z
part(Vector3.new(20,.2,160), Vector3.new(0,.1,20), C(122,112,104), M.Asphalt)
for i=-6,11 do part(Vector3.new(.5,.05,3), Vector3.new(0,.22,i*8), C(235,215,120), M.SmoothPlastic) end
for _,s in {-1,1} do
	part(Vector3.new(7,.5,160), Vector3.new(s*13.5,.25,20), C(165,160,150), M.Concrete)
	local cols = {C(196,110,84),C(120,150,140),C(214,180,120),C(140,110,150)}
	for i=0,7 do
		local z, h = 2+i*17, 13+((i*5+(s>0 and 3 or 0))%7)
		local x = s*24
		part(Vector3.new(14,h,15), Vector3.new(x,h/2,z), cols[(i+(s>0 and 1 or 3))%4+1], M.Brick)
		part(Vector3.new(15,.8,16), Vector3.new(x,h+.4,z), C(90,74,66), M.Wood)
		local fx = x - s*7.05
		part(Vector3.new(.3,5,2.6), Vector3.new(fx,2.9,z), C(84,54,40), M.WoodPlanks)
		for _,dz in {-4.6,4.6} do
			part(Vector3.new(.25,3.4,3), Vector3.new(fx,8.5,z+dz), C(240,235,220), M.Wood)
			local w = part(Vector3.new(.3,2.8,2.4), Vector3.new(fx-s*.05,8.5,z+dz), C(255,214,140), M.Neon)
		end
		part(Vector3.new(.5,9,.5), Vector3.new(s*10.8,4.9,z-8), C(40,42,48), M.Metal)
		part(Vector3.new(1.2,1.2,1.2), Vector3.new(s*10.8,9.7,z-8), C(255,225,160), M.Neon, Enum.PartType.Ball)
	end
end
-- faces: GUI frames only, nothing uploaded
-- one prebuilt card per expression; swapped by moving it (GUI changes show one capture late, geometry does not)
local function face(head)
	local cards = {}
	local k = C(28,22,24)
	for _,kind in {"calm","blink","shock"} do
		local card = Instance.new("Part"); card.Name = "Face_"..kind; card.Size = Vector3.new(1.2,1.2,.05); card.Transparency = 1
		card.CanCollide = false; card.Massless = true
		local w = Instance.new("Weld"); w.Part0 = head; w.Part1 = card; w.Parent = card; card.Parent = head
		local g = Instance.new("SurfaceGui"); g.Face = Enum.NormalId.Front; g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; g.PixelsPerStud = 300; g.LightInfluence = .6; g.Parent = card
		local function fr(x,y,wd,h,col,round,rot)
			local f = Instance.new("Frame"); f.AnchorPoint = Vector2.new(.5,.5); f.Position = UDim2.fromScale(x,y); f.Size = UDim2.fromScale(wd,h)
			f.BackgroundColor3 = col; f.BorderSizePixel = 0; f.Rotation = rot or 0
			local u = Instance.new("UICorner"); u.CornerRadius = UDim.new(round or 1,0); u.Parent = f; f.Parent = g
		end
		local sh, bl = kind=="shock", kind=="blink"
		for i,x in {.31,.69} do
			fr(x,.45,sh and .17 or .13, bl and .03 or (sh and .26 or .2),k)
			if not bl then fr(x+.025,.41,.04,.05,C(255,255,255)) end
			fr(x,sh and .16 or .26,.22,.05,k,.5,sh and (i==1 and -14 or 14) or 0)
		end
		if sh then fr(.5,.76,.16,.2,k) else fr(.5,.73,.26,.05,k) end
		cards[kind] = w
	end
	return cards
end
local Players = game:GetService("Players")
local function rig(name, skin, shirt, pants, hair)
	local m = Players:CreateHumanoidModelFromDescription(Instance.new("HumanoidDescription"), Enum.HumanoidRigType.R6)
	m.Name = name
	for _,d in m:GetDescendants() do
		if d:IsA("LuaSourceContainer") or d:IsA("Accessory") or d:IsA("Shirt") or d:IsA("Pants") or d:IsA("ShirtGraphic") or d:IsA("BodyColors") or d:IsA("Decal") then d:Destroy() end
	end
	local hum = m:FindFirstChildOfClass("Humanoid"); if hum then hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None end
	for _,p in m:GetChildren() do if p:IsA("BasePart") then
		p.Anchored = p.Name == "HumanoidRootPart"; p.CanCollide = false
		p.Color = (p.Name=="Torso" and shirt) or (p.Name:find("Leg") and pants) or skin
		if p.Name:find("Arm") then p.Color = shirt end
	end end
	local head = m.Head
	local function add(size, cf, col)
		local p = Instance.new("Part"); p.Size = size; p.Color = col; p.Material = M.SmoothPlastic; p.CanCollide = false; p.Massless = true
		local w = Instance.new("Weld"); w.Part0 = head; w.Part1 = p; w.C0 = cf; w.Parent = p; p.Parent = head
	end
	add(Vector3.new(1.34,.35,1.34), CFrame.new(0,.62,.04), hair)
	add(Vector3.new(1.34,.8,.3), CFrame.new(0,.25,.56), hair)
	for i=-1,1 do add(Vector3.new(.42,.42,.5), CFrame.new(i*.42,.66,-.42)*CFrame.Angles(.5,i*.3,i*.35), hair) end
	local j = {}
	for _,d in m:GetDescendants() do if d:IsA("Motor6D") then j[d.Name] = d end end
	m.Parent = F
	return {m=m, root=m.HumanoidRootPart, j=j, face=face(head)}
end
local A = CFrame.Angles
local REST = {
	RootJoint=A(-math.pi/2,0,math.pi), Neck=CFrame.new(0,1,0)*A(-math.pi/2,0,math.pi),
	["Right Shoulder"]=CFrame.new(1,.5,0)*A(0,math.pi/2,0), ["Left Shoulder"]=CFrame.new(-1,.5,0)*A(0,-math.pi/2,0),
	["Right Hip"]=CFrame.new(1,-1,0)*A(0,math.pi/2,0), ["Left Hip"]=CFrame.new(-1,-1,0)*A(0,-math.pi/2,0) }
local hero = rig("Hero", C(234,184,146), C(232,120,40), C(52,60,92), C(92,52,32))
local b1 = rig("Baker", C(150,104,78), C(120,150,130), C(80,80,86), C(30,26,28))
local b2 = rig("Mail", C(244,206,176), C(110,130,170), C(66,62,60), C(176,130,70))
local function ss(a,b,t) t = math.clamp((t-a)/(b-a),0,1); return t*t*(3-2*t) end
local function pose(c, p)
	local j = c.j
	j["Right Shoulder"].C0 = CFrame.new(1,.5,0)*A(0,0,p.out or 0)*A(0,math.pi/2,0)*A(0,0,p.ra or 0); j["Left Shoulder"].C0 = CFrame.new(-1,.5,0)*A(0,0,-(p.out or 0))*A(0,-math.pi/2,0)*A(0,0,-(p.la or 0))
	j["Right Hip"].C0 = REST["Right Hip"]*A(0,0,p.rl or 0); j["Left Hip"].C0 = REST["Left Hip"]*A(0,0,-(p.ll or 0))
	j.Neck.C0 = REST.Neck*A(p.nod or 0,0,p.turn or 0); j.RootJoint.C0 = REST.RootJoint*A(p.lean or 0,0,0)
end
local function setface(c, kind, t)
	if kind=="calm" and ((t+.9)%2.1) < .1 then kind = "blink" end
	for k,w in c.face do w.C0 = k==kind and CFrame.new(0,0,-.64) or CFrame.new(0,0,.1) end
end
local L = game:GetService("Lighting")
for _,e in L:GetDescendants() do if e:IsA("BloomEffect") then e.Intensity = .25; e.Size = 16; e.Threshold = 1.6 end
	if e:IsA("DepthOfFieldEffect") or e:IsA("BlurEffect") then e.Enabled = false end end
L.ClockTime = 16.6; L.GeographicLatitude = 25; L.Brightness = 2.6; L.Ambient = C(150,134,124); L.OutdoorAmbient = C(176,156,142)

-- ===== background dressing: all original parts, no store models =====
local R = Random.new(7)
local function ball(d,pos,col,mat) return part(Vector3.new(d,d,d),pos,col,mat,Enum.PartType.Ball) end
part(Vector3.new(600,.1,600), Vector3.new(0,.04,150), C(112,150,84), M.Grass)
for _,s in {-1,1} do
	for i=0,7 do
		local z = 2+i*17
		-- shop front: awning stripes + sign
		local cols = {C(206,70,62),C(58,120,160),C(226,160,52),C(96,140,84)}
		local ac = cols[(i+(s>0 and 2 or 0))%4+1]
		for k=-3,3 do
			local p = part(Vector3.new(3.2,.25,1.5), Vector3.new(s*15.6,6.1,z+k*1.5), k%2==0 and ac or C(244,236,220), M.Fabric)
			p.CFrame = CFrame.new(O+Vector3.new(s*15.6,6.1,z+k*1.5))*CFrame.Angles(0,0,s*.3)
		end
		local names = {"BAKERY","BOOKS","TOYS","CAFE","POST","SHOES","PIZZA","BANK"}
		local sg = part(Vector3.new(.4,1.8,8), Vector3.new(s*16.7,8,z), C(64,46,40), M.Wood)
		local g = Instance.new("SurfaceGui"); g.Face = s>0 and Enum.NormalId.Left or Enum.NormalId.Right
		g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud; g.PixelsPerStud = 50; g.LightInfluence = .3; g.Parent = sg
		local tl = Instance.new("TextLabel"); tl.Size = UDim2.fromScale(1,1); tl.BackgroundTransparency = 1; tl.TextScaled = true
		tl.Font = Enum.Font.FredokaOne; tl.TextColor3 = C(255,240,200); tl.Text = names[(i+(s>0 and 4 or 0))%8+1]; tl.Parent = g
		-- tree in a planter, set back so cameras stay clear
		if i > 0 then
			part(Vector3.new(2.4,1.2,2.4), Vector3.new(s*13.4,1,z+8.5), C(140,92,66), M.Brick)
			part(Vector3.new(.8,5,.8), Vector3.new(s*13.4,4,z+8.5), C(98,68,48), M.Wood)
			for k=1,5 do ball(R:NextNumber(3,4.2), Vector3.new(s*13.4+R:NextNumber(-1.1,1.1),7.2+R:NextNumber(-.8,1.6),z+8.5+R:NextNumber(-1.1,1.1)), C(84+k*8,138+k*6,70), M.Grass) end
		end
		-- bench
		if i%2==1 then
			part(Vector3.new(1.4,.25,4.4), Vector3.new(s*14.6,1.8,z), C(150,104,66), M.WoodPlanks)
			part(Vector3.new(.25,1.4,4.4), Vector3.new(s*15.2,2.6,z), C(150,104,66), M.WoodPlanks)
			for _,dz in {-1.7,1.7} do part(Vector3.new(1.2,1.3,.3), Vector3.new(s*14.6,1.1,z+dz), C(44,46,52), M.Metal) end
		end
	end
	-- parked cars
	for i,z in {24,48,78} do
		local col = ({C(196,60,56),C(70,120,180),C(236,196,80)})[(i+(s>0 and 1 or 0))%3+1]
		local x = s*7.9
		part(Vector3.new(3.8,1.5,8.4), Vector3.new(x,1.5,z), col)
		part(Vector3.new(3.4,1.4,4.4), Vector3.new(x,2.9,z+.4), C(176,206,222), M.Glass).Transparency = 0
		part(Vector3.new(3.5,.25,4.5), Vector3.new(x,3.7,z+.4), col)
		for _,dx in {-1.2,1.2} do ball(.6, Vector3.new(x+dx,1.6,z-4.1), C(255,240,200), M.Neon) end
		for _,dx in {-1.7,1.7} do for _,dz in {-2.6,2.6} do
			local w = part(Vector3.new(.6,1.5,1.5), Vector3.new(x+dx,.85,z+dz), C(34,34,38), nil, Enum.PartType.Cylinder) end end
	end
end
-- bunting across the street
for _,z in {20,42,66} do
	for k=-12,12 do
		local u = k/12; local y = 10.2+u*u*2.4
		local p = part(Vector3.new(.7,.9,.08), Vector3.new(u*11,y-.45,z), ({C(226,70,66),C(250,206,80),C(80,160,200),C(110,180,110)})[(k+12)%4+1], M.Fabric)
		part(Vector3.new(.95,.08,.08), Vector3.new(u*11,y,z), C(60,56,54))
	end
end
-- town hall with clock tower closes the end of the street
part(Vector3.new(50,20,14), Vector3.new(0,10,150), C(226,208,176), M.Limestone)
part(Vector3.new(54,1.6,17), Vector3.new(0,20.6,150), C(122,74,62), M.Wood)
for k=-3,3 do part(Vector3.new(2,15,2), Vector3.new(k*6.4,7.5,141.5), C(244,236,220), M.Marble) end
part(Vector3.new(46,1.6,4), Vector3.new(0,15.6,141.5), C(244,236,220), M.Marble)
part(Vector3.new(13,40,13), Vector3.new(0,32,150), C(214,192,156), M.Limestone)
for k=0,5 do part(Vector3.new(15-k*2.5,2.2,15-k*2.5), Vector3.new(0,53+k*2.2,150), C(122,74,62), M.Wood) end
local ck = part(Vector3.new(.6,9,9), Vector3.new(0,44,143.2), C(255,246,214), M.Neon, Enum.PartType.Cylinder)
ck.CFrame = CFrame.new(O+Vector3.new(0,44,143.2))*CFrame.Angles(0,math.pi/2,0)
part(Vector3.new(.6,3.6,.3), Vector3.new(0,45.6,142.7), C(40,34,34)); part(Vector3.new(2.8,.6,.3), Vector3.new(-1.2,44,142.7), C(40,34,34))
-- hills, forest edge and block clouds
for k=1,11 do local x=-300+k*50; ball(R:NextNumber(110,170), Vector3.new(x,R:NextNumber(-34,-14),R:NextNumber(260,320)), C(96+k%3*12,146+k%4*6,92), M.Grass) end
for k=1,26 do
	local x = R:NextNumber(-95,95); if math.abs(x) > 30 then
		local z = R:NextNumber(150,200); local h = R:NextNumber(9,16)
		part(Vector3.new(1.6,h*.5,1.6), Vector3.new(x,h*.25,z), C(92,66,48), M.Wood)
		for j=0,2 do part(Vector3.new(9-j*2.6,h*.3,9-j*2.6), Vector3.new(x,h*.5+j*h*.26,z), C(64+j*12,118+j*12,76), M.Grass) end
	end
end
local clouds = {}
for k=1,9 do
	local cx,cy,cz = -150+k*32, R:NextNumber(62,125), R:NextNumber(200,270)
	for j=1,5 do table.insert(clouds, {ball(R:NextNumber(12,22), Vector3.new(cx+(j-3)*8,cy+R:NextNumber(-2,3),cz), C(250,248,246)), O+Vector3.new(cx+(j-3)*8,cy+R:NextNumber(-2,3),cz)}) end
end
local birds = {}
for k=1,4 do local b = {} for _,s in {-1,1} do local p = part(Vector3.new(1.8,.12,.6), Vector3.zero, C(50,50,60)); table.insert(b,{p,s}) end; birds[k]=b end
local townies = {}
for k,v in {{-11.8,26,1},{12,40,-1},{-12.2,56,-1},{11.6,18,1},{12.4,70,1},{-11.6,12,1}} do
	local pal = {C(206,92,96),C(96,124,176),C(190,158,84),C(134,110,160),C(98,150,130),C(170,120,90)}
	local sk = {C(234,190,156),C(134,92,68),C(202,152,116)}
	townies[k] = {rig("Towny"..k, sk[k%3+1], pal[k], C(70+k*6,68,76), ({C(60,38,28),C(28,24,26),C(170,120,66)})[k%3+1]), v}
end
local sp = workspace:FindFirstChild("SpawnLocation"); if sp then sp.Transparency = 1; for _,d in sp:GetChildren() do if d:IsA("Decal") then d.Transparency = 1 end end end
F.Parent = workspace
local T = __T__  -- event times from the voice: stop walking, jump, land, realise, reply
_G.ITT_FRAME = function(t)
	local walk = math.min(t,T.stop); local z = 10 - walk*13/T.stop
	local amp = 1 - ss(T.stop-.25,T.stop,t); local s = math.sin(t*9)*.7*amp
	local ju = math.clamp((t-T.jump)/(T.land-T.jump),0,1); local up = 4*ju*(1-ju)
	local pre = ss(T.jump-.2,T.jump-.03,t)*(1-ss(T.jump-.02,T.jump+.06,t)); local sq = ss(T.land-.03,T.land+.05,t)*(1-ss(T.land+.08,T.land+.3,t))
	local shock = ss(T.real,T.real+.2,t)
	local drop = ss(T.real+1.0,T.real+1.45,t)
	local drift = math.sin(t*3)*.03
	hero.root.CFrame = CFrame.new(O+Vector3.new(0,3.2+math.abs(math.sin(t*9))*.08*amp+up*4.2-(pre+sq)*.25,z))
	pose(hero,{ra=s+drift-pre*.6, la=-s-drift-pre*.6, rl=-s+up*.35, ll=s-up*.35, out=up*2.2+shock*.62*(1-drop), lean=shock*.1-(pre+sq)*.16-drop*.1, nod=up*.15-shock*.12-drop*.1, turn=drop*math.sin((t-T.real)*3.2)*.45})
	setface(hero, (t>=T.real or (ju>0 and ju<1 and t>T.jump+.25)) and "shock" or "calm", t)
	for i,b in {b1,b2} do
		local side = i==1 and -1 or 1; local d = .2+.1*i
		local rr = ss(T.jump+d,T.jump+d+.2,t); local idle = math.sin(t*2.2+i*1.7)
		b.root.CFrame = CFrame.lookAt(O+Vector3.new(side*3.6,3.2,10+i*1.5), O+Vector3.new(side*1.5,3.2,-12))
		pose(b,{ra=.5*(1-rr)+idle*.15+rr*1.3*(i==1 and .2 or 1), la=idle*.1+rr*(i==1 and 1.4 or .2), nod=idle*.04-rr*up*.2, turn=side*-.2, lean=rr*.06})
		setface(b, rr>.5 and "shock" or "calm", t+i*.7)
	end
	for k,w in townies do
		local c,v = w[1],w[2]; local x,z0,dir = v[1],v[2],v[3]
		local gone = math.min(t,T.jump+.25+k*.05); local stop = ss(T.jump+.2+k*.05,T.jump+.4+k*.05,t)
		local zz = z0 - dir*gone*3.2; local sw = math.sin(gone*8+k)*.6*(1-stop)
		local face = CFrame.lookAt(O+Vector3.new(x,3.5,zz), O+Vector3.new(x,3.5,zz-dir))
		local look = CFrame.lookAt(O+Vector3.new(x,3.5,zz), O+Vector3.new(0,3.5,-3))
		c.root.CFrame = face:Lerp(look,stop)
		pose(c,{ra=sw, la=-sw, rl=-sw, ll=sw, nod=math.sin(t*2+k)*.03}); setface(c, stop>.5 and "shock" or "calm", t+k*.4)
	end
	for _,c in clouds do c[1].Position = c[2]+Vector3.new(t*1.6,0,0) end
	for k,b in birds do for _,w in b do
		local p = O+Vector3.new(-40+k*9+t*9, 46+k*3, 120+k*6); local f = math.sin(t*11+k)*.5
		w[1].CFrame = CFrame.new(p)*CFrame.Angles(0,0,w[2]*f)*CFrame.new(w[2]*.9,0,0)
	end end
	local u = ss(0,T.stop+.2,t); local k = ss(T.real-.05,T.real+.4,t); local dr = math.max(0,t-T.real-.4)
	local pos = O+Vector3.new(2.6-2.2*u+dr*.5, 8.4-2.6*u-k*.4, -7.5-u*6.5+k*2.3+dr*.25)
	local look = O+Vector3.new(0, 4.4+up*2.6+k*.5, z)
	local sh = t>T.land and math.exp(-(t-T.land)*8)*.14 or 0
	pos += Vector3.new(math.sin(t*71),math.sin(t*57),0)*sh
	workspace.CurrentCamera.FieldOfView = 60
	return string.format("%.4f,%.4f,%.4f,%.4f,%.4f,%.4f", pos.X,pos.Y,pos.Z,look.X,look.Y,look.Z)
end
local sc = 0; for _,d in workspace:GetDescendants() do if d:IsA("LuaSourceContainer") then sc += 1 end end
return "built, scripts in workspace: "..sc
