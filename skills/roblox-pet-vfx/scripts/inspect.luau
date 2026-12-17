-- Read-only. Select a set of animal models in Studio Edit or pass an explicit array below.
local function inspect(models)
 local result = {}
 local function xyz(v)
  return {math.round(v.X*100)/100,math.round(v.Y*100)/100,math.round(v.Z*100)/100}
 end
 for _,m in models do
  if not m:IsA("Model") then continue end
  local root=m:GetPivot()
  local row={path=m:GetFullName(),title=m:GetAttribute("DisplayName") or m.Name,parts={}}
  for _,p in m:GetDescendants() do
   if p:IsA("BasePart") and p.Transparency<.95 then
    local skin=p:FindFirstChildOfClass("SurfaceAppearance")
    table.insert(row.parts,{path=p:GetFullName(),size=xyz(p.Size),pivotPosition=xyz(root:PointToObjectSpace(p.Position)),
     skinned=p:FindFirstChildWhichIsA("Bone",true)~=nil,hasSurface=skin~=nil,
     hasMask=skin~=nil and skin.EmissiveMaskContent~=Content.none})
   end
  end
  table.insert(result,row)
 end
 return game:GetService("HttpService"):JSONEncode(result)
end
return inspect(game:GetService("Selection"):Get())
