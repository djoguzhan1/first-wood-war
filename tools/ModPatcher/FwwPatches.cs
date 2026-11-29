using Mono.Cecil;
using Mono.Cecil.Cil;
using Mono.Cecil.Rocks;

namespace ModPatcher;

internal sealed class ModProfile
{
    public string ProfileName { get; set; } = "default";
    public int NutsAmount { get; set; } = 999999;
    public int MaxUnlockedLevel { get; set; } = 10;
    public ModModules Modules { get; set; } = new();
    public BugFixModules BugFixes { get; set; } = new();
}

internal sealed class ModModules
{
    public bool UnlimitedNuts { get; set; } = true;
    public bool UnlockAllGatesNoLevel { get; set; } = true;
    public bool UnlockLevelsUpToMax { get; set; } = true;
    public bool MenuUiAndSaveSafety { get; set; } = true;
    public bool CalmLevelCappedBot { get; set; } = true;
    public bool EclipseVisualFixes { get; set; } = false;
    public bool RemasteredEnhanced { get; set; } = false;
}

internal sealed class BugFixModules
{
    public bool OfflineServicesAndSlots { get; set; } = true;
    public bool PlayerPrefsAndPooling { get; set; } = true;
    public bool CombatUnitsAndAuras { get; set; } = true;
    public bool MenuUpgradesAndUi { get; set; } = true;
}

/// <summary>
/// Strictly-typed, fail-fast Mono.Cecil patches for First Wood War v2.4 (vc53).
/// Resolves all cross-assembly types strictly from Unity 4's Managed DLLs (never .NET 8 BCL).
/// Uses SimplifyMacros/OptimizeMacros around every edit to guarantee zero short-branch overflow.
/// </summary>
internal static class FwwPatches
{
    public static List<string> ApplyProfile(ModuleDefinition module, ModProfile profile)
    {
        if (profile.NutsAmount <= 0 || profile.NutsAmount > 16_000_000)
        {
            throw new InvalidOperationException(
                $"NutsAmount ({profile.NutsAmount}) must be in [1..16000000] to remain exact in IEEE-754 float32 (MEService PlayerPrefs.SetFloat).");
        }
        if (profile.MaxUnlockedLevel < 1 || profile.MaxUnlockedLevel > 35)
        {
            throw new InvalidOperationException(
                $"MaxUnlockedLevel ({profile.MaxUnlockedLevel}) must be in [1..35].");
        }

        var refs = new Unity4Refs(module);
        var patched = new List<string>();

        if (profile.Modules.UnlimitedNuts)
        {
            PatchPlayerInfoSetupResources(module, refs, profile.NutsAmount);
            patched.Add("PlayerInfo.setupResources");

            PatchMainLoaderUpdateUserResources(module, refs, profile.NutsAmount);
            patched.Add("MainLoader.updateUserResources");

            PatchPlayerResourcesSpentMetaOnly(module, refs, profile.NutsAmount);
            patched.Add("PlayerResources.spent(PlayerResources)");
        }

        if (profile.Modules.UnlockAllGatesNoLevel)
        {
            PatchUnitDataBranchItemIsEnabledNode(module);
            patched.Add("UnitDataBranchItem.isEnabledNode(UnitDataBranchType)");

            PatchUnitDataBranchItemGetUpgradeCost(module);
            patched.Add("UnitDataBranchItem.getUpgradeCost");

            PatchUnitDataBranchItemBoughtFrontier(module, refs);
            patched.Add("UnitDataBranchItem.hasBoughtDescendant");
            patched.Add("UnitDataBranchItem.collectBoughtFrontier");
            patched.Add("UnitDataBranchItem.updateBoughtNextNodes");
            patched.Add("UnitDataBranchItem.canUpgrade(UnitDataBranchType,PlayerResources,int)");

            PatchBuildingMainBoughtFrontier(module);
            patched.Add("BuildingMain.OnLateLoad");
            patched.Add("BuildingMain.checkEnabled");
            patched.Add("BuildingMain.checkTowerEnabled");
            patched.Add("BuildingMain.checkUpgrades");
            patched.Add("BuildingMain.upgradeUnitDo(int,int,UnitDataBranchItem)");

            PatchPlayerMainTowerBoughtFrontier(module);
            patched.Add("PlayerMain.$showTurretUpgradeWindow$1663.$.MoveNext");
            patched.Add("PlayerMain.turretUpgradeWindowUpdate(playerId)");

            PatchUpgradesMainSwipeGate(module, "OnEnable");
            patched.Add("UpgradesMain.OnEnable");

            PatchUpgradesMainSwipeGate(module, "OnDisable");
            patched.Add("UpgradesMain.OnDisable");

            PatchUpgradesSpecialItemUpdateInfo(module);
            patched.Add("UpgradesSpecialItem.updateInfo");
        }

        if (profile.Modules.UnlockLevelsUpToMax)
        {
            PatchMenuPointsIsNextLevel(module, profile.MaxUnlockedLevel);
            patched.Add("MenuPoints.isNextLevel");
        }

        if (profile.Modules.MenuUiAndSaveSafety)
        {
            PatchUIHideObjectsByPrefsOnPrefsUpdate(module, refs);
            patched.Add("UIHideObjectsByPrefs.OnPrefsUpdate");

            PatchUIInnerDragRemoveLevel1Gate(module, "OnDragBegin");
            patched.Add("UIInnerDrag.OnDragBegin");

            PatchUIInnerDragRemoveLevel1Gate(module, "OnDragMove");
            patched.Add("UIInnerDrag.OnDragMove");

            PatchUIInnerDragRemoveLevel1Gate(module, "OnDragEnd");
            patched.Add("UIInnerDrag.OnDragEnd");

            PatchMainLoaderContinueLoadingAfterRegister(module);
            patched.Add("MainLoader.continueLoadingAfterRegister");

            PatchMainLoaderSetLoadPrefs(module);
            patched.Add("MainLoader.setLoadPrefs");

            PatchUIShowObjectsByPrefsOnPrefsUpdate(module, refs);
            patched.Add("UIShowObjectsByPrefs.OnPrefsUpdate");
        }

        FwwEnhancedRefs? enhancedRefs = profile.Modules.RemasteredEnhanced ? new FwwEnhancedRefs(module) : null;

        if (profile.Modules.CalmLevelCappedBot)
        {
            PatchCalmLevelCappedBot(module, refs, enhancedRefs);
            patched.Add("ComputerBotArmy.allowUnitByLevel");
            patched.Add("ComputerBotArmy.allowTowerByLevel");
            patched.Add("ComputerBotArmy.getEnemyOpenedItemsK");
            patched.Add("ComputerBotArmy.getUnitObjectForBuild");
            patched.Add("ComputerBotArmy.canBuildUnit");
            patched.Add("ComputerBotArmy.checkUnitRestrictions");
            patched.Add("ComputerBotArmy.canUpgradeTo(TurretInfo)");
            patched.Add("ComputerBotArmy.canBuild(int,int,UnitDataBranchType)");
            patched.Add("ComputerBotMain.UpdateHalf");
            patched.Add("ComputerBotSpecial.DoDecision");
            patched.Add("Players.addBonus");
            patched.Add("UnitMain.destroyRPC(botSelfKillBonus)");
        }

        if (enhancedRefs != null)
        {
            PatchRemasteredBootstrap(module, enhancedRefs);
            patched.Add("MainLoader.Start(FwwEnhanced)");
            patched.Add("App.Awake(FwwEnhanced)");
            patched.Add("App.toggleSpeed(FwwEnhanced)");
        }

        var bugPatched = BugfixPatches.ApplyUnityScriptFixes(module, profile);
        patched.AddRange(bugPatched);

        if (profile.Modules.EclipseVisualFixes)
        {
            patched.AddRange(EclipseVisualPatches.Apply(module));
        }

        if (enhancedRefs != null)
        {
            PatchRemasteredCombatHooks(module, enhancedRefs);
            patched.Add("UnitMain.onCreate(FwwEnhanced)");
            patched.Add("UnitMain.getDamage(FwwEnhanced)");
            patched.Add("UnitMain.getSpeed(FwwEnhanced)");
            patched.Add("UnitMain.OnHit(FwwEnhanced)");
            patched.Add("UnitMain.destroyRPC(FwwEnhanced)");
            patched.Add("Players.castSpecialMagicRPC(FwwEnhanced)");
        }

        VerifyUnity4AssemblyHygiene(module);
        return patched;
    }

    // =========================================================================
    // Module A: Unlimited Nuts (999999) — strictly meta wallet, zero bot impact
    // =========================================================================

    private static void PatchPlayerInfoSetupResources(ModuleDefinition module, Unity4Refs refs, int nutsAmount)
    {
        var method = FindMethod(module, "PlayerInfo", "setupResources", p => p.Count == 1 && p[0].ParameterType.Name == "PlayerResources");
        var prType = FindType(module, "PlayerResources");
        var defaultGoldField = FindField(prType, "defaultGold");

        EditBody(method, (body, il) =>
        {
            var first = body.Instructions[0];
            // resources.defaultGold = nutsAmount;
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_I4, nutsAmount));
            il.InsertBefore(first, il.Create(OpCodes.Stfld, defaultGoldField));

            // Service.user.properties.setRawValue(Service.user.slotId, "ResourcesGold", (double)nutsAmount);
            EmitSetRawGold(il, first, refs, nutsAmount);
        });
    }

    private static void PatchMainLoaderUpdateUserResources(ModuleDefinition module, Unity4Refs refs, int nutsAmount)
    {
        var method = FindMethod(module, "MainLoader", "updateUserResources", p => p.Count == 0);

        EditBody(method, (body, il) =>
        {
            // Find the exact anchor: ldstr "PlayerLevelPoints" right after the active-slot guard branch.
            var anchor = body.Instructions.FirstOrDefault(
                ins => ins.OpCode == OpCodes.Ldstr && (string)ins.Operand == "PlayerLevelPoints")
                ?? throw new InvalidOperationException("MainLoader.updateUserResources: anchor 'PlayerLevelPoints' not found");

            var prev = anchor.Previous
                ?? throw new InvalidOperationException("MainLoader.updateUserResources: unexpected start of method");
            if (prev.OpCode != OpCodes.Bne_Un)
            {
                throw new InvalidOperationException(
                    $"MainLoader.updateUserResources: expected Bne_Un before PlayerLevelPoints, got {prev.OpCode}");
            }

            // if (Service.user.properties.getValue("ResourcesGold") < (double)nutsAmount)
            //     Service.user.properties.setRawValue(Service.user.slotId, "ResourcesGold", (double)nutsAmount);
            il.InsertBefore(anchor, il.Create(OpCodes.Ldsfld, refs.ServiceUserField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, refs.UserPropertiesField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldstr, "ResourcesGold"));
            il.InsertBefore(anchor, il.Create(OpCodes.Callvirt, refs.PropertiesGetValue));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldc_R8, (double)nutsAmount));
            il.InsertBefore(anchor, il.Create(OpCodes.Bge, anchor));

            EmitSetRawGold(il, anchor, refs, nutsAmount);
        });
    }

    private static void PatchPlayerResourcesSpentMetaOnly(ModuleDefinition module, Unity4Refs refs, int nutsAmount)
    {
        var prType = FindType(module, "PlayerResources");
        var method = FindMethod(module, "PlayerResources", "spent", p => p.Count == 1 && p[0].ParameterType.Name == "PlayerResources");
        var playerInfoType = FindType(module, "PlayerInfo");
        var metaResourcesField = FindField(playerInfoType, "resources");
        var setGold = FindMethod(prType, "set_gold", p => p.Count == 1 && p[0].ParameterType.Name == "Int32");

        EditBody(method, (body, il) =>
        {
            var vanillaEntry = body.Instructions[0];
            // if (this == PlayerInfo.resources) {
            //     Service.user.properties.setRawValue(Service.user.slotId, "ResourcesGold", (double)nutsAmount);
            //     this.gold = nutsAmount;
            //     return;
            // }
            // (all other PlayerResources instances — human & bot in-match wood/mana — execute 100% vanilla)
            il.InsertBefore(vanillaEntry, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(vanillaEntry, il.Create(OpCodes.Ldsfld, metaResourcesField));
            il.InsertBefore(vanillaEntry, il.Create(OpCodes.Bne_Un, vanillaEntry));

            EmitSetRawGold(il, vanillaEntry, refs, nutsAmount);

            il.InsertBefore(vanillaEntry, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(vanillaEntry, il.Create(OpCodes.Ldc_I4, nutsAmount));
            il.InsertBefore(vanillaEntry, il.Create(OpCodes.Callvirt, setGold));
            il.InsertBefore(vanillaEntry, il.Create(OpCodes.Ret));
        });
    }

    // =========================================================================
    // Module B: All Units & Towers/Gates Unlocked From Start, Unbought, No Level Limit
    // =========================================================================

    private static void PatchUnitDataBranchItemIsEnabledNode(ModuleDefinition module)
    {
        var method = FindMethod(
            module,
            "UnitDataBranchItem",
            "isEnabledNode",
            p => p.Count == 1 && p[0].ParameterType.Name == "UnitDataBranchType");

        var body = new MethodBody(method) { InitLocals = false };
        var il = body.GetILProcessor();
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Ret));
        method.Body = body;
    }

    private static void PatchUnitDataBranchItemGetUpgradeCost(ModuleDefinition module)
    {
        var itemType = FindType(module, "UnitDataBranchItem");
        var method = FindMethod(
            itemType,
            "getUpgradeCost",
            p => p.Count == 2 && p[0].ParameterType.Name == "UnitDataBranchType" && p[1].ParameterType.Name == "Boolean");
        var inGameCostBoolField = FindField(itemType, "inGameCostBool");
        var prType = FindType(module, "PlayerResources");
        var defaultLevelField = FindField(prType, "defaultLevel");

        EditBody(method, (body, il) =>
        {
            var insList = body.Instructions;

            // Bugfix: vanilla checks `RuntimeServices.EqualityOperator(this.inGameCost, true) && inGame`
            // (always false, allocating a fresh PlayerResources + boxing bool on every single call!).
            // Replace with `this.inGameCostBool && inGame`.
            bool fixedCacheCheck = false;
            for (int i = 0; i <= insList.Count - 5; i++)
            {
                if (IsLdargThis(insList[i], body)
                    && insList[i + 1].OpCode == OpCodes.Ldfld && ((FieldReference)insList[i + 1].Operand).Name == "inGameCost"
                    && IsIntConst(insList[i + 2], 1)
                    && insList[i + 3].OpCode == OpCodes.Box
                    && insList[i + 4].OpCode == OpCodes.Call && ((MethodReference)insList[i + 4].Operand).Name == "EqualityOperator")
                {
                    insList[i + 1].Operand = inGameCostBoolField;
                    il.Remove(insList[i + 4]);
                    il.Remove(insList[i + 3]);
                    il.Remove(insList[i + 2]);
                    fixedCacheCheck = true;
                    break;
                }
            }
            if (!fixedCacheCheck)
            {
                throw new InvalidOperationException("UnitDataBranchItem.getUpgradeCost: EqualityOperator(inGameCost, true) pattern not found");
            }

            // Locate exact !inGame tail: callvirt PlayerResources::set_mana(int32) followed by ldloc.1; ret
            Instruction? setManaCall = null;
            for (int i = 0; i < insList.Count - 2; i++)
            {
                if (insList[i].OpCode == OpCodes.Callvirt
                    && insList[i].Operand is MethodReference mr
                    && mr.DeclaringType.Name == "PlayerResources"
                    && mr.Name == "set_mana"
                    && insList[i + 1].OpCode == OpCodes.Ldloc
                    && insList[i + 2].OpCode == OpCodes.Ret)
                {
                    setManaCall = insList[i];
                    break;
                }
            }

            if (setManaCall == null)
            {
                throw new InvalidOperationException("UnitDataBranchItem.getUpgradeCost: expected set_mana -> ldloc -> ret tail not found");
            }

            var returnLoad = setManaCall.Next!;
            var locVar = (VariableDefinition)returnLoad.Operand;

            // Insert BEFORE returnLoad so existing `br returnLoad` from the inGame==true branch still jumps directly to returnLoad.
            // In the !inGame branch, execution falls through set_mana(0) into:
            //   playerResources.defaultLevel = 0;
            il.InsertBefore(returnLoad, il.Create(OpCodes.Ldloc, locVar));
            il.InsertBefore(returnLoad, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(returnLoad, il.Create(OpCodes.Stfld, defaultLevelField));
        });
    }

    // -------------------------------------------------------------------------
    // Player-Only Bought-Frontier Traversal (Skipped-Tier In-Match Support)
    // -------------------------------------------------------------------------
    // Because UnlockAllGatesNoLevel lets the player buy ANY unit/tower tier directly
    // (e.g. Unit_0-5, Unit_6-5, Tower_0-2) without buying intermediate tiers (0-1..0-4,
    // 6-0..6-4, Tower_0-1), vanilla's step-by-step tree checks hide those branches
    // and show zero upgrade buttons in-match.
    //
    // Fix (100% player-only via `!Players.isBot(playerId)`, ZERO Bot impact,
    // ZERO modification to `isBought` save keys):
    //   1. UnitDataBranchItem.hasBoughtDescendant(node, type, depth)
    //   2. UnitDataBranchItem.collectBoughtFrontier(node, type, result, depth)
    //   3. UnitDataBranchItem.updateBoughtNextNodes(type)
    //   4. UnitDataBranchItem.canUpgrade(type, resources, playerId):
    //        human (playerId > 0 && !Players.isBot(playerId)) -> updateBoughtNextNodes(type)
    //        bot / other -> vanilla updateNextNodes()
    //   5. BuildingMain.OnLateLoad / checkEnabled / checkTowerEnabled:
    //        allow Tier-0 root for human player when `isBought || hasBoughtDescendant`
    //   6. BuildingMain.checkUpgrades: move `forceCheckUpgradesPanel = false` after loop
    //      BuildingMain.upgradeUnitDo: refresh normal button wood cost label on upgrade
    //   7. PlayerMain.showTurretUpgradeWindow & turretUpgradeWindowUpdate:
    //        call `canUpgrade(Tower, null, playerId)` so skipped-tier towers work too.
    private static void PatchUnitDataBranchItemBoughtFrontier(ModuleDefinition module, Unity4Refs refs)
    {
        var itemType = FindType(module, "UnitDataBranchItem");
        var nodeType = FindType(module, "UnitDataNode");
        var branchTypeEnum = FindType(module, "UnitDataBranchType");
        var upgradeStructType = FindType(module, "UnitDataBranchItemUpgrade");
        var prType = FindType(module, "PlayerResources");
        var playersType = FindType(module, "Players");

        var getNextNodes = FindMethod(nodeType, "getNextNodes", p => p.Count == 0);
        var isBought = FindMethod(itemType, "isBought", p => p.Count == 1 && p[0].ParameterType.Name == "UnitDataBranchType");
        var updateNextNodes = FindMethod(itemType, "updateNextNodes", p => p.Count == 0);
        var playersIsBot = FindMethod(playersType, "isBot", p => p.Count == 1 && p[0].ParameterType.Name == "Int32");

        var upgradeField = FindField(itemType, "upgrade");
        var upCountField = FindField(upgradeStructType, "count");
        var upNodesField = FindField(upgradeStructType, "nodes");
        var upCanField = FindField(upgradeStructType, "can");
        var upCostField = FindField(upgradeStructType, "cost");

        // 1. public static bool hasBoughtDescendant(UnitDataBranchItem node, UnitDataBranchType type, int depth)
        var hasBoughtDesc = new MethodDefinition(
            "hasBoughtDescendant",
            MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig,
            refs.BoolType);
        hasBoughtDesc.Parameters.Add(new ParameterDefinition("node", ParameterAttributes.None, itemType));
        hasBoughtDesc.Parameters.Add(new ParameterDefinition("type", ParameterAttributes.None, branchTypeEnum));
        hasBoughtDesc.Parameters.Add(new ParameterDefinition("depth", ParameterAttributes.None, refs.Int32Type));
        itemType.Methods.Add(hasBoughtDesc);
        {
            var body = new MethodBody(hasBoughtDesc) { InitLocals = true };
            var vChildren = new VariableDefinition(new ArrayType(itemType));
            var vI = new VariableDefinition(refs.Int32Type);
            var vChild = new VariableDefinition(itemType);
            body.Variables.Add(vChildren);
            body.Variables.Add(vI);
            body.Variables.Add(vChild);

            var il = body.GetILProcessor();
            var retFalse = il.Create(OpCodes.Ldc_I4_0);
            var retTrue = il.Create(OpCodes.Ldc_I4_1);
            var loopCond = il.Create(OpCodes.Ldloc, vI);
            var loopNext = il.Create(OpCodes.Ldloc, vI);

            // if (!node || depth > 12) return false;
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Call, refs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, retFalse));
            il.Append(il.Create(OpCodes.Ldarg_2));
            il.Append(il.Create(OpCodes.Ldc_I4, 12));
            il.Append(il.Create(OpCodes.Bgt, retFalse));

            // UnitDataBranchItem[] children = node.getNextNodes();
            // if (children == null) return false;
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Callvirt, getNextNodes));
            il.Append(il.Create(OpCodes.Stloc, vChildren));
            il.Append(il.Create(OpCodes.Ldloc, vChildren));
            il.Append(il.Create(OpCodes.Brfalse, retFalse));

            // for (int i = 0; i < children.Length; i++)
            il.Append(il.Create(OpCodes.Ldc_I4_0));
            il.Append(il.Create(OpCodes.Stloc, vI));
            il.Append(il.Create(OpCodes.Br, loopCond));

            var loopBody = il.Create(OpCodes.Ldloc, vChildren);
            il.Append(loopBody);
            il.Append(il.Create(OpCodes.Ldloc, vI));
            il.Append(il.Create(OpCodes.Ldelem_Ref));
            il.Append(il.Create(OpCodes.Stloc, vChild));

            // if ((bool)child) { if (child.isBought(type) || hasBoughtDescendant(child, type, depth + 1)) return true; }
            il.Append(il.Create(OpCodes.Ldloc, vChild));
            il.Append(il.Create(OpCodes.Call, refs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, loopNext));

            il.Append(il.Create(OpCodes.Ldloc, vChild));
            il.Append(il.Create(OpCodes.Ldarg_1));
            il.Append(il.Create(OpCodes.Callvirt, isBought));
            il.Append(il.Create(OpCodes.Brtrue, retTrue));

            il.Append(il.Create(OpCodes.Ldloc, vChild));
            il.Append(il.Create(OpCodes.Ldarg_1));
            il.Append(il.Create(OpCodes.Ldarg_2));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Add));
            il.Append(il.Create(OpCodes.Call, hasBoughtDesc));
            il.Append(il.Create(OpCodes.Brtrue, retTrue));

            il.Append(loopNext);
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Add));
            il.Append(il.Create(OpCodes.Stloc, vI));

            il.Append(loopCond);
            il.Append(il.Create(OpCodes.Ldloc, vChildren));
            il.Append(il.Create(OpCodes.Callvirt, refs.ArrayGetLength));
            il.Append(il.Create(OpCodes.Blt, loopBody));

            il.Append(retFalse);
            il.Append(il.Create(OpCodes.Ret));

            il.Append(retTrue);
            il.Append(il.Create(OpCodes.Ret));

            body.OptimizeMacros();
            hasBoughtDesc.Body = body;
        }

        // 2. public static void collectBoughtFrontier(UnitDataBranchItem node, UnitDataBranchType type, ArrayList result, int depth)
        var collectFrontier = new MethodDefinition(
            "collectBoughtFrontier",
            MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig,
            refs.VoidType);
        collectFrontier.Parameters.Add(new ParameterDefinition("node", ParameterAttributes.None, itemType));
        collectFrontier.Parameters.Add(new ParameterDefinition("type", ParameterAttributes.None, branchTypeEnum));
        collectFrontier.Parameters.Add(new ParameterDefinition("result", ParameterAttributes.None, refs.ArrayListType));
        collectFrontier.Parameters.Add(new ParameterDefinition("depth", ParameterAttributes.None, refs.Int32Type));
        itemType.Methods.Add(collectFrontier);
        {
            var body = new MethodBody(collectFrontier) { InitLocals = true };
            var vChildren = new VariableDefinition(new ArrayType(itemType));
            var vI = new VariableDefinition(refs.Int32Type);
            var vChild = new VariableDefinition(itemType);
            body.Variables.Add(vChildren);
            body.Variables.Add(vI);
            body.Variables.Add(vChild);

            var il = body.GetILProcessor();
            var retIns = il.Create(OpCodes.Ret);
            var loopCond = il.Create(OpCodes.Ldloc, vI);
            var loopNext = il.Create(OpCodes.Ldloc, vI);
            var recurseLabel = il.Create(OpCodes.Ldloc, vChild);

            // if (!node || depth > 12) return;
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Call, refs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, retIns));
            il.Append(il.Create(OpCodes.Ldarg_3));
            il.Append(il.Create(OpCodes.Ldc_I4, 12));
            il.Append(il.Create(OpCodes.Bgt, retIns));

            // UnitDataBranchItem[] children = node.getNextNodes();
            // if (children == null) return;
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Callvirt, getNextNodes));
            il.Append(il.Create(OpCodes.Stloc, vChildren));
            il.Append(il.Create(OpCodes.Ldloc, vChildren));
            il.Append(il.Create(OpCodes.Brfalse, retIns));

            il.Append(il.Create(OpCodes.Ldc_I4_0));
            il.Append(il.Create(OpCodes.Stloc, vI));
            il.Append(il.Create(OpCodes.Br, loopCond));

            // Safety cap: UnitButton.upgrades has 2 slots; stop once Unit frontier reaches 2.
            var loopBody = il.Create(OpCodes.Ldarg_1);
            var afterCapCheck = il.Create(OpCodes.Ldloc, vChildren);
            il.Append(loopBody);
            il.Append(il.Create(OpCodes.Brtrue, afterCapCheck)); // type != UnitDataBranchType.Unit (0)
            il.Append(il.Create(OpCodes.Ldarg_2));
            il.Append(il.Create(OpCodes.Callvirt, refs.ArrayListGetCount));
            il.Append(il.Create(OpCodes.Ldc_I4_2));
            il.Append(il.Create(OpCodes.Bge, retIns));

            il.Append(afterCapCheck);
            il.Append(il.Create(OpCodes.Ldloc, vI));
            il.Append(il.Create(OpCodes.Ldelem_Ref));
            il.Append(il.Create(OpCodes.Stloc, vChild));

            il.Append(il.Create(OpCodes.Ldloc, vChild));
            il.Append(il.Create(OpCodes.Call, refs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, loopNext));

            // if (child.isBought(type)) { if (!result.Contains(child)) result.Add(child); } else recurse
            il.Append(il.Create(OpCodes.Ldloc, vChild));
            il.Append(il.Create(OpCodes.Ldarg_1));
            il.Append(il.Create(OpCodes.Callvirt, isBought));
            il.Append(il.Create(OpCodes.Brfalse, recurseLabel));

            il.Append(il.Create(OpCodes.Ldarg_2));
            il.Append(il.Create(OpCodes.Ldloc, vChild));
            il.Append(il.Create(OpCodes.Callvirt, refs.ArrayListContains));
            il.Append(il.Create(OpCodes.Brtrue, loopNext));

            il.Append(il.Create(OpCodes.Ldarg_2));
            il.Append(il.Create(OpCodes.Ldloc, vChild));
            il.Append(il.Create(OpCodes.Callvirt, refs.ArrayListAdd));
            il.Append(il.Create(OpCodes.Pop));
            il.Append(il.Create(OpCodes.Br, loopNext));

            // else collectBoughtFrontier(child, type, result, depth + 1);
            il.Append(recurseLabel);
            il.Append(il.Create(OpCodes.Ldarg_1));
            il.Append(il.Create(OpCodes.Ldarg_2));
            il.Append(il.Create(OpCodes.Ldarg_3));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Add));
            il.Append(il.Create(OpCodes.Call, collectFrontier));

            il.Append(loopNext);
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Add));
            il.Append(il.Create(OpCodes.Stloc, vI));

            il.Append(loopCond);
            il.Append(il.Create(OpCodes.Ldloc, vChildren));
            il.Append(il.Create(OpCodes.Callvirt, refs.ArrayGetLength));
            il.Append(il.Create(OpCodes.Blt, loopBody));

            il.Append(retIns);

            body.OptimizeMacros();
            collectFrontier.Body = body;
        }

        // 3. public virtual void updateBoughtNextNodes(UnitDataBranchType type)
        var updateBought = new MethodDefinition(
            "updateBoughtNextNodes",
            MethodAttributes.Public | MethodAttributes.Virtual | MethodAttributes.HideBySig | MethodAttributes.NewSlot,
            refs.VoidType);
        updateBought.Parameters.Add(new ParameterDefinition("type", ParameterAttributes.None, branchTypeEnum));
        itemType.Methods.Add(updateBought);
        {
            var body = new MethodBody(updateBought) { InitLocals = true };
            var vList = new VariableDefinition(refs.ArrayListType);
            var vCount = new VariableDefinition(refs.Int32Type);
            var vArray = new VariableDefinition(new ArrayType(itemType));
            var vI = new VariableDefinition(refs.Int32Type);
            body.Variables.Add(vList);
            body.Variables.Add(vCount);
            body.Variables.Add(vArray);
            body.Variables.Add(vI);

            var il = body.GetILProcessor();
            var fallbackLabel = il.Create(OpCodes.Ldarg_0);
            var loopCond = il.Create(OpCodes.Ldloc, vI);

            // ArrayList list = new ArrayList();
            // collectBoughtFrontier(this, type, list, 0);
            il.Append(il.Create(OpCodes.Newobj, refs.ArrayListCtor));
            il.Append(il.Create(OpCodes.Stloc, vList));
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldarg_1));
            il.Append(il.Create(OpCodes.Ldloc, vList));
            il.Append(il.Create(OpCodes.Ldc_I4_0));
            il.Append(il.Create(OpCodes.Call, collectFrontier));

            // int count = list.Count;
            // if (count <= 0) { updateNextNodes(); return; }
            il.Append(il.Create(OpCodes.Ldloc, vList));
            il.Append(il.Create(OpCodes.Callvirt, refs.ArrayListGetCount));
            il.Append(il.Create(OpCodes.Stloc, vCount));
            il.Append(il.Create(OpCodes.Ldloc, vCount));
            il.Append(il.Create(OpCodes.Ldc_I4_0));
            il.Append(il.Create(OpCodes.Ble, fallbackLabel));

            // UnitDataBranchItem[] array = new UnitDataBranchItem[count];
            il.Append(il.Create(OpCodes.Ldloc, vCount));
            il.Append(il.Create(OpCodes.Newarr, itemType));
            il.Append(il.Create(OpCodes.Stloc, vArray));

            il.Append(il.Create(OpCodes.Ldc_I4_0));
            il.Append(il.Create(OpCodes.Stloc, vI));
            il.Append(il.Create(OpCodes.Br, loopCond));

            var loopBody = il.Create(OpCodes.Ldloc, vArray);
            il.Append(loopBody);
            il.Append(il.Create(OpCodes.Ldloc, vI));
            il.Append(il.Create(OpCodes.Ldloc, vList));
            il.Append(il.Create(OpCodes.Ldloc, vI));
            il.Append(il.Create(OpCodes.Callvirt, refs.ArrayListGetItem));
            il.Append(il.Create(OpCodes.Castclass, itemType));
            il.Append(il.Create(OpCodes.Stelem_Ref));

            il.Append(il.Create(OpCodes.Ldloc, vI));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Add));
            il.Append(il.Create(OpCodes.Stloc, vI));

            il.Append(loopCond);
            il.Append(il.Create(OpCodes.Ldloc, vCount));
            il.Append(il.Create(OpCodes.Blt, loopBody));

            // upgrade.count = count;
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, upgradeField));
            il.Append(il.Create(OpCodes.Ldloc, vCount));
            il.Append(il.Create(OpCodes.Stfld, upCountField));
            // upgrade.nodes = array;
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, upgradeField));
            il.Append(il.Create(OpCodes.Ldloc, vArray));
            il.Append(il.Create(OpCodes.Stfld, upNodesField));
            // upgrade.can = new bool[count];
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, upgradeField));
            il.Append(il.Create(OpCodes.Ldloc, vCount));
            il.Append(il.Create(OpCodes.Newarr, refs.BoolType));
            il.Append(il.Create(OpCodes.Stfld, upCanField));
            // upgrade.cost = new PlayerResources[count];
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, upgradeField));
            il.Append(il.Create(OpCodes.Ldloc, vCount));
            il.Append(il.Create(OpCodes.Newarr, prType));
            il.Append(il.Create(OpCodes.Stfld, upCostField));
            il.Append(il.Create(OpCodes.Ret));

            // Fallback: vanilla updateNextNodes()
            il.Append(fallbackLabel);
            il.Append(il.Create(OpCodes.Callvirt, updateNextNodes));
            il.Append(il.Create(OpCodes.Ret));

            body.OptimizeMacros();
            updateBought.Body = body;
        }

        // 4. Patch UnitDataBranchItem.canUpgrade(UnitDataBranchType, PlayerResources, int32):
        //    if (playerId > 0 && !Players.isBot(playerId)) updateBoughtNextNodes(type); else updateNextNodes();
        var canUpgrade3 = FindMethod(
            itemType,
            "canUpgrade",
            p => p.Count == 3
                 && p[0].ParameterType.Name == "UnitDataBranchType"
                 && p[1].ParameterType.Name == "PlayerResources"
                 && p[2].ParameterType.Name == "Int32");

        EditBody(canUpgrade3, (body, il) =>
        {
            var ins = body.Instructions;
            if (ins.Count < 3
                || !IsLdargThis(ins[0], body)
                || ins[1].OpCode != OpCodes.Callvirt
                || ((MethodReference)ins[1].Operand).Name != "updateNextNodes")
            {
                throw new InvalidOperationException("UnitDataBranchItem.canUpgrade(3): unexpected prefix");
            }

            var vanillaLdarg = ins[0];
            var afterUpdate = ins[2];

            // if (playerId <= 0 || Players.isBot(playerId)) goto vanillaLdarg;
            // this.updateBoughtNextNodes(type);
            // goto afterUpdate;
            il.InsertBefore(vanillaLdarg, il.Create(OpCodes.Ldarg_3));
            il.InsertBefore(vanillaLdarg, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(vanillaLdarg, il.Create(OpCodes.Ble, vanillaLdarg));

            il.InsertBefore(vanillaLdarg, il.Create(OpCodes.Ldarg_3));
            il.InsertBefore(vanillaLdarg, il.Create(OpCodes.Call, playersIsBot));
            il.InsertBefore(vanillaLdarg, il.Create(OpCodes.Brtrue, vanillaLdarg));

            il.InsertBefore(vanillaLdarg, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(vanillaLdarg, il.Create(OpCodes.Ldarg_1));
            il.InsertBefore(vanillaLdarg, il.Create(OpCodes.Callvirt, updateBought));
            il.InsertBefore(vanillaLdarg, il.Create(OpCodes.Br, afterUpdate));
        });
    }

    private static void PatchBuildingMainBoughtFrontier(ModuleDefinition module)
    {
        var bmType = FindType(module, "BuildingMain");
        var itemType = FindType(module, "UnitDataBranchItem");
        var playersType = FindType(module, "Players");
        var unitButtonType = FindType(module, "UnitButton");
        var buType = FindType(module, "BuildingUnit");
        var prType = FindType(module, "PlayerResources");
        var skillsType = FindType(module, "Skills");

        var hasBoughtDesc = FindMethod(itemType, "hasBoughtDescendant", p => p.Count == 3);
        var playersIsBot = FindMethod(playersType, "isBot", p => p.Count == 1 && p[0].ParameterType.Name == "Int32");
        var playerIdField = FindField(bmType, "playerId");
        var buildingUnitsField = FindField(bmType, "buildingUnits");
        var buildingTowersField = FindField(bmType, "buildingTowers");
        var forceCheckField = FindField(bmType, "forceCheckUpgradesPanel");
        var spriteButtonsField = FindField(bmType, "spriteButtons");

        // 1. BuildingMain.OnLateLoad: keep unit button active / tower unlocked when human player bought any descendant
        var onLateLoad = FindMethod(bmType, "OnLateLoad", p => p.Count == 0);
        EditBody(onLateLoad, (body, il) =>
        {
            var ins = body.Instructions;
            int patchedSites = 0;

            for (int i = 0; i <= ins.Count - 7; i++)
            {
                if (IsLdargThis(ins[i], body)
                    && ins[i + 1].OpCode == OpCodes.Ldfld
                    && ins[i + 1].Operand is FieldReference arrField
                    && (arrField.Name == "buildingUnits" || arrField.Name == "buildingTowers")
                    && ins[i + 2].OpCode == OpCodes.Ldloc
                    && ins[i + 3].OpCode == OpCodes.Ldelem_Ref
                    && (IsIntConst(ins[i + 4], 0) || IsIntConst(ins[i + 4], 1))
                    && ins[i + 5].OpCode == OpCodes.Callvirt
                    && ((MethodReference)ins[i + 5].Operand).Name == "isBought"
                    && ins[i + 6].OpCode == OpCodes.Brtrue)
                {
                    var idxVar = (VariableDefinition)ins[i + 2].Operand;
                    int branchTypeConst = arrField.Name == "buildingUnits" ? 0 : 1;
                    var skipDisable = (Instruction)ins[i + 6].Operand;
                    var disableStart = ins[i + 7];

                    // if (!Players.isBot(this.playerId) && hasBoughtDescendant(arr[num], branchTypeConst, 0)) goto skipDisable;
                    il.InsertBefore(disableStart, il.Create(OpCodes.Ldarg_0));
                    il.InsertBefore(disableStart, il.Create(OpCodes.Ldfld, playerIdField));
                    il.InsertBefore(disableStart, il.Create(OpCodes.Call, playersIsBot));
                    il.InsertBefore(disableStart, il.Create(OpCodes.Brtrue, disableStart));

                    il.InsertBefore(disableStart, il.Create(OpCodes.Ldarg_0));
                    il.InsertBefore(disableStart, il.Create(OpCodes.Ldfld, arrField.Name == "buildingUnits" ? buildingUnitsField : buildingTowersField));
                    il.InsertBefore(disableStart, il.Create(OpCodes.Ldloc, idxVar));
                    il.InsertBefore(disableStart, il.Create(OpCodes.Ldelem_Ref));
                    il.InsertBefore(disableStart, il.Create(OpCodes.Ldc_I4, branchTypeConst));
                    il.InsertBefore(disableStart, il.Create(OpCodes.Ldc_I4_0));
                    il.InsertBefore(disableStart, il.Create(OpCodes.Call, hasBoughtDesc));
                    il.InsertBefore(disableStart, il.Create(OpCodes.Brtrue, skipDisable));

                    patchedSites++;
                    i += 14;
                }
            }

            if (patchedSites != 2)
            {
                throw new InvalidOperationException($"BuildingMain.OnLateLoad: expected 2 isBought sites (units+towers), patched {patchedSites}");
            }
        });

        // 2. BuildingMain.checkEnabled & checkTowerEnabled:
        //    allow building Tier-0 root when human player bought any descendant in that branch
        foreach (var checkName in new[] { "checkEnabled", "checkTowerEnabled" })
        {
            var checkMethod = FindMethod(bmType, checkName, p => p.Count == 1 && p[0].ParameterType.Name == "UnitDataBranchItem");
            EditBody(checkMethod, (body, il) =>
            {
                var ins = body.Instructions;
                // Expected prefix (after SimplifyMacros):
                //   0: ldc.i4 (0 or 1); 1: stloc vType; 2: ldarg 1; 3: ldloc vType;
                //   4: callvirt isBought; 5: ldc.i4 1; 6: bne.un retFalse; 7: ldarg 0 (checkCost)
                if (ins.Count < 9
                    || ins[1].OpCode != OpCodes.Stloc
                    || ins[4].OpCode != OpCodes.Callvirt || ((MethodReference)ins[4].Operand).Name != "isBought"
                    || !IsIntConst(ins[5], 1)
                    || ins[6].OpCode != OpCodes.Bne_Un)
                {
                    throw new InvalidOperationException($"BuildingMain.{checkName}: unexpected vanilla IL pattern");
                }

                var typeVar = (VariableDefinition)ins[1].Operand;
                var retFalse = (Instruction)ins[6].Operand;
                var checkCost = ins[7];

                // Replace `ldc.i4.1; bne.un retFalse` with:
                //   brtrue checkCost
                //   if (Players.isBot(this.playerId)) goto retFalse;
                //   if (!UnitDataBranchItem.hasBoughtDescendant(unit, type, 0)) goto retFalse;
                ins[5].OpCode = OpCodes.Brtrue;
                ins[5].Operand = checkCost;
                il.Remove(ins[6]);

                il.InsertBefore(checkCost, il.Create(OpCodes.Ldarg_0));
                il.InsertBefore(checkCost, il.Create(OpCodes.Ldfld, playerIdField));
                il.InsertBefore(checkCost, il.Create(OpCodes.Call, playersIsBot));
                il.InsertBefore(checkCost, il.Create(OpCodes.Brtrue, retFalse));

                il.InsertBefore(checkCost, il.Create(OpCodes.Ldarg_1));
                il.InsertBefore(checkCost, il.Create(OpCodes.Ldloc, typeVar));
                il.InsertBefore(checkCost, il.Create(OpCodes.Ldc_I4_0));
                il.InsertBefore(checkCost, il.Create(OpCodes.Call, hasBoughtDesc));
                il.InsertBefore(checkCost, il.Create(OpCodes.Brfalse, retFalse));
            });
        }

        // 3. BuildingMain.checkUpgrades:
        //    Vanilla bug clears `forceCheckUpgradesPanel = false` inside the `for` loop (after num == 0),
        //    preventing num == 1..5 from refreshing when forceCheckUpgradesPanel triggered!
        //    Move the clear right after the loop before `ret`.
        var checkUpgrades = FindMethod(bmType, "checkUpgrades", p => p.Count == 0);
        EditBody(checkUpgrades, (body, il) =>
        {
            var ins = body.Instructions;
            int idx = -1;
            for (int i = 0; i <= ins.Count - 4; i++)
            {
                if (IsLdargThis(ins[i], body)
                    && IsIntConst(ins[i + 1], 0)
                    && ins[i + 2].OpCode == OpCodes.Stfld
                    && ((FieldReference)ins[i + 2].Operand).Name == "forceCheckUpgradesPanel")
                {
                    idx = i;
                    break;
                }
            }
            if (idx < 0)
            {
                throw new InvalidOperationException("BuildingMain.checkUpgrades: forceCheckUpgradesPanel = false not found");
            }

            var oldStart = ins[idx];
            var afterClear = ins[idx + 3];
            RetargetBranches(body, oldStart, afterClear);
            il.Remove(ins[idx + 2]);
            il.Remove(ins[idx + 1]);
            il.Remove(ins[idx]);

            // Insert `this.forceCheckUpgradesPanel = false;` right before final `ret` (preserving early-exit branch to ret).
            var finalRet = ins[ins.Count - 1];
            if (finalRet.OpCode != OpCodes.Ret)
            {
                throw new InvalidOperationException("BuildingMain.checkUpgrades: expected final Ret");
            }
            // Only the loop fall-through reaches the clear; early-exit branches already jump to finalRet.
            il.InsertBefore(finalRet, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(finalRet, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(finalRet, il.Create(OpCodes.Stfld, forceCheckField));
        });

        // 4. BuildingMain.upgradeUnitDo(int, int, UnitDataBranchItem):
        //    Also update the normal button's displayed wood spawn cost to the upgraded unit's wood cost!
        var upgradeUnitDo = FindMethod(
            bmType,
            "upgradeUnitDo",
            p => p.Count == 3 && p[2].ParameterType.Name == "UnitDataBranchItem");
        var endUpgradeMethod = FindMethod(unitButtonType, "endUpgrade", p => p.Count == 0);
        var setCostMethod = FindMethod(unitButtonType, "setCost", p => p.Count == 1 && p[0].ParameterType.Name == "Int32");
        var buCostField = FindField(buType, "cost");
        var getWoodMethod = FindMethod(prType, "get_wood", p => p.Count == 0);
        var skillsGetValueInt = FindMethod(
            skillsType,
            "getValue",
            p => p.Count == 3 && p[0].ParameterType.Name == "Int32" && p[1].ParameterType.Name == "String" && p[2].ParameterType.Name == "Int32");

        EditBody(upgradeUnitDo, (body, il) =>
        {
            var ins = body.Instructions;
            // Find `callvirt UnitButton::updateNormal` and locate the StartCoroutine_Auto call start right after `brfalse ret`
            int brfalseIdx = -1;
            for (int i = 0; i < ins.Count - 2; i++)
            {
                if (ins[i].OpCode == OpCodes.Call
                    && ((MethodReference)ins[i].Operand).Name == "op_Inequality"
                    && ins[i + 1].OpCode == OpCodes.Brfalse)
                {
                    brfalseIdx = i + 1;
                    break;
                }
            }
            if (brfalseIdx < 0)
            {
                throw new InvalidOperationException("BuildingMain.upgradeUnitDo: spriteButtons[buttonIndex] != null check not found");
            }

            var unitDataLocal = body.Variables[1]; // [1] BuildingUnit
            if (unitDataLocal.VariableType.Name != "BuildingUnit")
            {
                throw new InvalidOperationException($"BuildingMain.upgradeUnitDo: expected local[1] BuildingUnit, got {unitDataLocal.VariableType.Name}");
            }

            var anchor = ins[brfalseIdx + 1];
            // spriteButtons[buttonIndex].endUpgrade();
            il.InsertBefore(anchor, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, spriteButtonsField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldarg_1));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldelem_Ref));
            il.InsertBefore(anchor, il.Create(OpCodes.Callvirt, endUpgradeMethod));

            // spriteButtons[buttonIndex].setCost(Skills.getValue(playerId, "units.cost", unitData.cost.wood));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, spriteButtonsField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldarg_1));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldelem_Ref));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, playerIdField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldstr, "units.cost"));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldloc, unitDataLocal));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, buCostField));
            il.InsertBefore(anchor, il.Create(OpCodes.Callvirt, getWoodMethod));
            il.InsertBefore(anchor, il.Create(OpCodes.Call, skillsGetValueInt));
            il.InsertBefore(anchor, il.Create(OpCodes.Callvirt, setCostMethod));
        });
    }

    private static void PatchPlayerMainTowerBoughtFrontier(ModuleDefinition module)
    {
        var pmType = FindType(module, "PlayerMain");
        var itemType = FindType(module, "UnitDataBranchItem");
        var pmPlayerIdField = FindField(pmType, "playerId");
        var canUpgrade3 = FindMethod(
            itemType,
            "canUpgrade",
            p => p.Count == 3
                 && p[0].ParameterType.Name == "UnitDataBranchType"
                 && p[1].ParameterType.Name == "PlayerResources"
                 && p[2].ParameterType.Name == "Int32");

        // 1. PlayerMain.$showTurretUpgradeWindow$1663.$.MoveNext:
        //    Replace `self.turretCurrentObject.updateNextNodes()` with
        //    `self.turretCurrentObject.canUpgrade(UnitDataBranchType.Tower, null, self.playerId)` (pop return)
        var showOuter = pmType.NestedTypes.FirstOrDefault(t => t.Name.StartsWith("$showTurretUpgradeWindow$", StringComparison.Ordinal))
            ?? throw new InvalidOperationException("PlayerMain.$showTurretUpgradeWindow$ nested type not found");
        var showEnum = showOuter.NestedTypes.FirstOrDefault(t => t.Name == "$")
            ?? throw new InvalidOperationException("PlayerMain.$showTurretUpgradeWindow$.$ enumerator not found");
        var selfField = showEnum.Fields.FirstOrDefault(f => f.FieldType.Name == "PlayerMain")
            ?? throw new InvalidOperationException("PlayerMain.$showTurretUpgradeWindow$.$ self field not found");
        var moveNext = FindMethod(showEnum, "MoveNext", p => p.Count == 0);

        EditBody(moveNext, (body, il) =>
        {
            var ins = body.Instructions;
            var callIns = ins.FirstOrDefault(x => x.OpCode == OpCodes.Callvirt
                && x.Operand is MethodReference mr
                && mr.DeclaringType.Name == "UnitDataBranchItem"
                && mr.Name == "updateNextNodes")
                ?? throw new InvalidOperationException("PlayerMain.showTurretUpgradeWindow: updateNextNodes() call not found");

            il.InsertBefore(callIns, il.Create(OpCodes.Ldc_I4_1)); // UnitDataBranchType.Tower
            il.InsertBefore(callIns, il.Create(OpCodes.Ldnull));
            il.InsertBefore(callIns, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(callIns, il.Create(OpCodes.Ldfld, selfField));
            il.InsertBefore(callIns, il.Create(OpCodes.Ldfld, pmPlayerIdField));
            callIns.Operand = canUpgrade3;
            il.InsertAfter(callIns, il.Create(OpCodes.Pop));
        });

        // 2. PlayerMain.turretUpgradeWindowUpdate:
        //    Replace 2-arg `turretCurrentObject.canUpgrade(Tower, null)` with
        //    3-arg `turretCurrentObject.canUpgrade(Tower, null, this.playerId)`.
        var turretUpdate = FindMethod(pmType, "turretUpgradeWindowUpdate", p => p.Count == 0);
        EditBody(turretUpdate, (body, il) =>
        {
            var ins = body.Instructions;
            var callIns = ins.FirstOrDefault(x => x.OpCode == OpCodes.Callvirt
                && x.Operand is MethodReference mr
                && mr.DeclaringType.Name == "UnitDataBranchItem"
                && mr.Name == "canUpgrade"
                && mr.Parameters.Count == 2)
                ?? throw new InvalidOperationException("PlayerMain.turretUpgradeWindowUpdate: 2-arg canUpgrade call not found");

            il.InsertBefore(callIns, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(callIns, il.Create(OpCodes.Ldfld, pmPlayerIdField));
            callIns.Operand = canUpgrade3;
        });
    }

    private static void PatchUpgradesMainSwipeGate(ModuleDefinition module, string methodName)
    {
        var method = FindMethod(module, "UpgradesMain", methodName, p => p.Count == 0);

        EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            // Verify exact 5-instruction prefix (after SimplifyMacros):
            //   ldstr "Level3Completed"; ldc.i4 0; call PlayerPrefsExt::GetInt; ldc.i4 1; bne.un ...
            if (ins.Count < 6
                || ins[0].OpCode != OpCodes.Ldstr || (string)ins[0].Operand != "Level3Completed"
                || !IsIntConst(ins[1], 0)
                || ins[2].OpCode != OpCodes.Call || ((MethodReference)ins[2].Operand).Name != "GetInt"
                || !IsIntConst(ins[3], 1)
                || ins[4].OpCode != OpCodes.Bne_Un)
            {
                throw new InvalidOperationException($"UpgradesMain.{methodName}: unexpected vanilla IL pattern");
            }

            for (int k = 0; k < 5; k++)
            {
                il.Remove(ins[0]);
            }
        });
    }

    private static void PatchUpgradesSpecialItemUpdateInfo(ModuleDefinition module)
    {
        var method = FindMethod(module, "UpgradesSpecialItem", "updateInfo", p => p.Count == 0);

        EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            int idx = -1;
            for (int i = 0; i <= ins.Count - 6; i++)
            {
                if (ins[i].OpCode == OpCodes.Ldstr && (string)ins[i].Operand == "Level10Completed"
                    && IsIntConst(ins[i + 1], 0)
                    && ins[i + 2].OpCode == OpCodes.Call && ((MethodReference)ins[i + 2].Operand).Name == "GetInt"
                    && IsIntConst(ins[i + 3], 1)
                    && ins[i + 4].OpCode == OpCodes.Bne_Un)
                {
                    idx = i;
                    break;
                }
            }

            if (idx < 0)
            {
                throw new InvalidOperationException("UpgradesSpecialItem.updateInfo: Level10Completed pattern not found");
            }

            var oldTarget = ins[idx];
            var newTarget = ins[idx + 5]; // ldarg.0; ldfld isBought
            RetargetBranches(body, oldTarget, newTarget);

            for (int k = 0; k < 5; k++)
            {
                il.Remove(ins[idx]);
            }
        });
    }

    // =========================================================================
    // Module C: Campaign Levels 1..N Unlocked + UI/Save/Tutorial Safety
    // =========================================================================

    private static void PatchMenuPointsIsNextLevel(ModuleDefinition module, int maxUnlockedLevel)
    {
        var mpType = FindType(module, "MenuPoints");
        var method = FindMethod(mpType, "isNextLevel", p => p.Count == 1 && p[0].ParameterType.Name == "Transform");
        var openZone = FindMethod(mpType, "openZone", p => p.Count == 1 && p[0].ParameterType.Name == "Int32");
        var isLevelCompleted = FindMethod(mpType, "isLevelCompleted", p => p.Count == 1 && p[0].ParameterType.Name == "Int32");
        var btnType = FindType(module, "ButtonLevelWindow");
        var levelIdField = FindField(btnType, "levelId");

        EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            // Find `stloc loc0` (stores ButtonLevelWindow into local 0) and keep IL_0000..stloc verbatim.
            int stlocIdx = -1;
            for (int i = 0; i < ins.Count; i++)
            {
                if (ins[i].OpCode == OpCodes.Stloc)
                {
                    stlocIdx = i;
                    break;
                }
            }

            if (stlocIdx < 0 || body.Variables.Count < 1 || body.Variables[0].VariableType.Name != "ButtonLevelWindow")
            {
                throw new InvalidOperationException("MenuPoints.isNextLevel: expected ButtonLevelWindow local 0 + stloc not found");
            }

            var btnVar = (VariableDefinition)ins[stlocIdx].Operand;

            // Remove everything after stloc
            while (ins.Count > stlocIdx + 1)
            {
                il.Remove(ins[ins.Count - 1]);
            }

            // if (btn.levelId >= 1 && btn.levelId <= maxUnlockedLevel) {
            //     this.openZone(btn.levelId - 1);
            //     return true;
            // }
            // return MenuPoints.isLevelCompleted(btn.levelId - 1);
            var checkVanilla = il.Create(OpCodes.Ldloc, btnVar);

            il.Append(il.Create(OpCodes.Ldloc, btnVar));
            il.Append(il.Create(OpCodes.Ldfld, levelIdField));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Blt, checkVanilla));

            il.Append(il.Create(OpCodes.Ldloc, btnVar));
            il.Append(il.Create(OpCodes.Ldfld, levelIdField));
            il.Append(il.Create(OpCodes.Ldc_I4, maxUnlockedLevel));
            il.Append(il.Create(OpCodes.Bgt, checkVanilla));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldloc, btnVar));
            il.Append(il.Create(OpCodes.Ldfld, levelIdField));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Sub));
            il.Append(il.Create(OpCodes.Callvirt, openZone));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Ret));

            il.Append(checkVanilla);
            il.Append(il.Create(OpCodes.Ldfld, levelIdField));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Sub));
            il.Append(il.Create(OpCodes.Call, isLevelCompleted));
            il.Append(il.Create(OpCodes.Ret));
        });
    }

    private static void PatchUIHideObjectsByPrefsOnPrefsUpdate(ModuleDefinition module, Unity4Refs refs)
    {
        var type = FindType(module, "UIHideObjectsByPrefs");
        var method = FindMethod(type, "OnPrefsUpdate", p => p.Count == 0);
        var keyField = FindField(type, "key");

        EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            // Find: ldarg 0; ldfld UIHideObjectsByPrefs::key; ldc.i4 0; call PlayerPrefsExt::GetInt(string, int32)
            int idx = -1;
            for (int i = 0; i <= ins.Count - 4; i++)
            {
                if (IsLdargThis(ins[i], body)
                    && ins[i + 1].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 1].Operand).Name == "key"
                    && IsIntConst(ins[i + 2], 0)
                    && ins[i + 3].OpCode == OpCodes.Call && ((MethodReference)ins[i + 3].Operand).Name == "GetInt")
                {
                    idx = i;
                    break;
                }
            }

            if (idx < 0)
            {
                throw new InvalidOperationException("UIHideObjectsByPrefs.OnPrefsUpdate: PlayerPrefsExt.GetInt(key, 0) not found");
            }

            var readPrefEntry = ins[idx];
            var afterGetInt = ins[idx + 4]; // ldarg.0; ldfld reqValue; bne.un ...

            // Evaluate effective value:
            //   (this.key == "Level1Completed") ? 1 : PlayerPrefsExt.GetInt(this.key, 0)
            var checkStart = il.Create(OpCodes.Ldarg_0);
            RetargetBranches(body, readPrefEntry, checkStart);

            il.InsertBefore(readPrefEntry, checkStart);
            il.InsertBefore(readPrefEntry, il.Create(OpCodes.Ldfld, keyField));
            il.InsertBefore(readPrefEntry, il.Create(OpCodes.Ldstr, "Level1Completed"));
            il.InsertBefore(readPrefEntry, il.Create(OpCodes.Call, refs.StringOpEquality));
            il.InsertBefore(readPrefEntry, il.Create(OpCodes.Brfalse, readPrefEntry));
            il.InsertBefore(readPrefEntry, il.Create(OpCodes.Ldc_I4_1));
            il.InsertBefore(readPrefEntry, il.Create(OpCodes.Br, afterGetInt));
        });
    }

    private static void PatchUIShowObjectsByPrefsOnPrefsUpdate(ModuleDefinition module, Unity4Refs refs)
    {
        var type = FindType(module, "UIShowObjectsByPrefs");
        var method = FindMethod(type, "OnPrefsUpdate", p => p.Count == 0);
        var keyField = FindField(type, "key");

        EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            // Find: ldarg 0; ldfld UIShowObjectsByPrefs::key; ldc.i4 0; call PlayerPrefsExt::GetInt(string, int32)
            int idx = -1;
            for (int i = 0; i <= ins.Count - 4; i++)
            {
                if (IsLdargThis(ins[i], body)
                    && ins[i + 1].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 1].Operand).Name == "key"
                    && IsIntConst(ins[i + 2], 0)
                    && ins[i + 3].OpCode == OpCodes.Call && ((MethodReference)ins[i + 3].Operand).Name == "GetInt")
                {
                    idx = i;
                    break;
                }
            }

            if (idx < 0)
            {
                throw new InvalidOperationException("UIShowObjectsByPrefs.OnPrefsUpdate: PlayerPrefsExt.GetInt(key, 0) not found");
            }

            var readPrefEntry = ins[idx];
            var afterGetInt = ins[idx + 4]; // ldarg.0; ldfld reqValue; bne.un ...

            // Evaluate effective value:
            //   this.key.StartsWith("MenuTutorial") ? 0 : PlayerPrefsExt.GetInt(this.key, 0)
            // Keeps all MenuTutorial overlays hidden and prevents UIButtonMessage.tutorialWaitForClickOn soft-lock,
            // while leaving Offers.enabled 100% untouched.
            var checkStart = il.Create(OpCodes.Ldarg_0);
            RetargetBranches(body, readPrefEntry, checkStart);

            il.InsertBefore(readPrefEntry, checkStart);
            il.InsertBefore(readPrefEntry, il.Create(OpCodes.Ldfld, keyField));
            il.InsertBefore(readPrefEntry, il.Create(OpCodes.Ldstr, "MenuTutorial"));
            il.InsertBefore(readPrefEntry, il.Create(OpCodes.Callvirt, refs.StringStartsWith));
            il.InsertBefore(readPrefEntry, il.Create(OpCodes.Brfalse, readPrefEntry));
            il.InsertBefore(readPrefEntry, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(readPrefEntry, il.Create(OpCodes.Br, afterGetInt));
        });
    }

    private static void PatchUIInnerDragRemoveLevel1Gate(ModuleDefinition module, string methodName)
    {
        var type = FindType(module, "UIInnerDrag");
        var method = FindMethod(type, methodName, _ => true);

        EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            // Verify exact 4-instruction prefix:
            //   ldstr "Level1Completed"; call PlayerPrefsExt::GetInt(string); brtrue IL_0014; br ret
            if (ins.Count < 5
                || ins[0].OpCode != OpCodes.Ldstr || (string)ins[0].Operand != "Level1Completed"
                || ins[1].OpCode != OpCodes.Call || ((MethodReference)ins[1].Operand).Name != "GetInt"
                || ins[2].OpCode != OpCodes.Brtrue
                || ins[3].OpCode != OpCodes.Br)
            {
                throw new InvalidOperationException($"UIInnerDrag.{methodName}: unexpected vanilla IL pattern");
            }

            for (int k = 0; k < 4; k++)
            {
                il.Remove(ins[0]);
            }
        });
    }

    private static void PatchMainLoaderContinueLoadingAfterRegister(ModuleDefinition module)
    {
        var method = FindMethod(module, "MainLoader", "continueLoadingAfterRegister", p => p.Count == 2);

        EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            // Find exact pattern:
            //   ldstr "LoadCounter"; ldc.i4.1; call GetInt; ldc.i4.1; beq newGameTarget;
            //   ldstr "Level1Completed"; ldc.i4.0; call GetInt; brtrue loadExistingTarget;
            int idx = -1;
            for (int i = 0; i <= ins.Count - 9; i++)
            {
                if (ins[i].OpCode == OpCodes.Ldstr && (string)ins[i].Operand == "LoadCounter"
                    && IsIntConst(ins[i + 1], 1)
                    && ins[i + 2].OpCode == OpCodes.Call && ((MethodReference)ins[i + 2].Operand).Name == "GetInt"
                    && IsIntConst(ins[i + 3], 1)
                    && ins[i + 4].OpCode == OpCodes.Beq
                    && ins[i + 5].OpCode == OpCodes.Ldstr && (string)ins[i + 5].Operand == "Level1Completed"
                    && IsIntConst(ins[i + 6], 0)
                    && ins[i + 7].OpCode == OpCodes.Call && ((MethodReference)ins[i + 7].Operand).Name == "GetInt"
                    && ins[i + 8].OpCode == OpCodes.Brtrue)
                {
                    idx = i;
                    break;
                }
            }

            if (idx < 0)
            {
                throw new InvalidOperationException(
                    "MainLoader.continueLoadingAfterRegister: LoadCounter || Level1Completed pattern not found");
            }

            var loadExistingTarget = (Instruction)ins[idx + 8].Operand;
            ins[idx + 4].OpCode = OpCodes.Bne_Un;
            ins[idx + 4].Operand = loadExistingTarget;

            // Remove the 4 Level1Completed instructions
            for (int k = 0; k < 4; k++)
            {
                il.Remove(ins[idx + 5]);
            }
        });
    }

    private static void PatchMainLoaderSetLoadPrefs(ModuleDefinition module)
    {
        var method = FindMethod(module, "MainLoader", "setLoadPrefs", p => p.Count == 0);

        EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            // Find: ldstr "Level3Completed"; ldc.i4.0; call GetInt; brtrue tutorialCompletedTarget
            int idx = -1;
            for (int i = 0; i <= ins.Count - 4; i++)
            {
                if (ins[i].OpCode == OpCodes.Ldstr && (string)ins[i].Operand == "Level3Completed"
                    && IsIntConst(ins[i + 1], 0)
                    && ins[i + 2].OpCode == OpCodes.Call && ((MethodReference)ins[i + 2].Operand).Name == "GetInt"
                    && ins[i + 3].OpCode == OpCodes.Brtrue)
                {
                    idx = i;
                    break;
                }
            }

            if (idx < 0)
            {
                throw new InvalidOperationException("MainLoader.setLoadPrefs: Level3Completed check not found");
            }

            var tutorialCompletedTarget = (Instruction)ins[idx + 3].Operand;
            var retIns = ins[ins.Count - 1];
            if (retIns.OpCode != OpCodes.Ret)
            {
                throw new InvalidOperationException("MainLoader.setLoadPrefs: expected final Ret instruction");
            }

            // Flip `brtrue tutorialCompletedTarget` -> `brfalse retIns`, then remove everything
            // between idx+4 and tutorialCompletedTarget (the entire MenuTutorial1/5/6-1/9 = 1 block).
            ins[idx + 3].OpCode = OpCodes.Brfalse;
            ins[idx + 3].Operand = retIns;

            while (ins[idx + 4] != tutorialCompletedTarget)
            {
                il.Remove(ins[idx + 4]);
            }
        });
    }

    // =========================================================================
    // Module E: Calm Level-Capped Non-Reactive Bot
    // =========================================================================
    // Prevents the vanilla Bot from escalating when the player uses high-tier units
    // or pushes aggressively, while keeping gameplay relaxed yet fun and progressive:
    //   1. Level-based Unit & Tower tier/branch cap (campaign only, AND-ed with vanilla map caps):
    //        L1-2:  Unit tier<=0, branch<=3  | Tower tier<=0, branch<=0
    //        L3-5:  Unit tier<=1, branch<=6  | Tower tier<=1, branch<=1
    //        L6-10: Unit tier<=2, branch<=9  | Tower tier<=2, branch<=2
    //        L11-18:Unit tier<=3, branch<=13 | Tower tier<=3, branch<=3
    //        L19-27:Unit tier<=4, branch<=16 | Tower tier<=3, branch<=3
    //        L28-35:Unit tier<=5, branch<=16 | Tower tier<=4, branch<=3
    //   2. ComputerBotArmy.getEnemyOpenedItemsK: decoupled from player's live unitK;
    //      returns steady level budget `220 + lvl * 55` (Skirmish: 1200).
    //   3. ComputerBotArmy.getUnitObjectForBuild: removes `if (procValue > 70f) buildLock = null;`
    //      panic-spam reset on aggressive player push.
    //   4. ComputerBotMain.UpdateHalf: calms decision interval from 2.0s -> 3.0s.
    //   5. ComputerBotSpecial.DoDecision: keeps timed Effect1 wave, disables reactive
    //      castle-push panic spells (Effect2 free wood & Effect0 AoE army wipe) for L1-15.
    //   6. Players.addBonus + UnitMain.destroyRPC: caps Bot kill-bounty wood at 35
    //      (human 100% vanilla) and fixes vanilla Bot self-kill bounty bug.
    private static void PatchCalmLevelCappedBot(ModuleDefinition module, Unity4Refs refs, FwwEnhancedRefs? enhanced)
    {
        var botArmyType = FindType(module, "ComputerBotArmy");
        var botMainType = FindType(module, "ComputerBotMain");
        var botSpecialType = FindType(module, "ComputerBotSpecial");
        var playersType = FindType(module, "Players");
        var playerMainType = FindType(module, "PlayerMain");
        var prType = FindType(module, "PlayerResources");
        var itemType = FindType(module, "UnitDataBranchItem");
        var buType = FindType(module, "BuildingUnit");
        var turretInfoType = FindType(module, "TurretInfo");
        var unitMainType = FindType(module, "UnitMain");

        // 1. Add ComputerBotArmy.allowUnitByLevel(int branch, int tier)
        var allowUnit = new MethodDefinition(
            "allowUnitByLevel",
            MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig,
            refs.BoolType);
        allowUnit.Parameters.Add(new ParameterDefinition("branch", ParameterAttributes.None, refs.Int32Type));
        allowUnit.Parameters.Add(new ParameterDefinition("tier", ParameterAttributes.None, refs.Int32Type));
        botArmyType.Methods.Add(allowUnit);
        if (enhanced != null)
        {
            var body = new MethodBody(allowUnit) { InitLocals = false };
            var il = body.GetILProcessor();
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldarg_1));
            il.Append(il.Create(OpCodes.Call, enhanced.ConfigAllowUnitByLevel));
            il.Append(il.Create(OpCodes.Ret));
            allowUnit.Body = body;
        }
        else
        {
            var body = new MethodBody(allowUnit) { InitLocals = true };
            var vLvl = new VariableDefinition(refs.Int32Type);
            var vMaxTier = new VariableDefinition(refs.Int32Type);
            var vMaxBranch = new VariableDefinition(refs.Int32Type);
            body.Variables.Add(vLvl);
            body.Variables.Add(vMaxTier);
            body.Variables.Add(vMaxBranch);

            var il = body.GetILProcessor();
            var retTrue = il.Create(OpCodes.Ldc_I4_1);
            var checkCaps = il.Create(OpCodes.Ldarg_1);

            // if (NetworkSolutionView.skirmishMode) return true;
            il.Append(il.Create(OpCodes.Ldsfld, refs.SkirmishModeField));
            il.Append(il.Create(OpCodes.Brtrue, retTrue));

            // int lvl = PlayerPrefsExt.GetInt("LastLevel", 1);
            il.Append(il.Create(OpCodes.Ldstr, "LastLevel"));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Call, refs.PlayerPrefsExtGetInt2));
            il.Append(il.Create(OpCodes.Stloc, vLvl));

            // defaults for L28-35: maxTier = 5, maxBranch = 16
            void EmitBracket(int upperLvl, int maxTier, int maxBranch, Instruction nextCheck)
            {
                il.Append(il.Create(OpCodes.Ldloc, vLvl));
                il.Append(il.Create(OpCodes.Ldc_I4, upperLvl));
                il.Append(il.Create(OpCodes.Bgt, nextCheck));
                il.Append(il.Create(OpCodes.Ldc_I4, maxTier));
                il.Append(il.Create(OpCodes.Stloc, vMaxTier));
                il.Append(il.Create(OpCodes.Ldc_I4, maxBranch));
                il.Append(il.Create(OpCodes.Stloc, vMaxBranch));
                il.Append(il.Create(OpCodes.Br, checkCaps));
            }

            var b2 = il.Create(OpCodes.Nop);
            var b3 = il.Create(OpCodes.Nop);
            var b4 = il.Create(OpCodes.Nop);
            var b5 = il.Create(OpCodes.Nop);
            var b6 = il.Create(OpCodes.Nop);

            EmitBracket(2, 0, 3, b2);
            il.Append(b2);
            EmitBracket(5, 1, 6, b3);
            il.Append(b3);
            EmitBracket(10, 2, 9, b4);
            il.Append(b4);
            EmitBracket(18, 3, 13, b5);
            il.Append(b5);
            EmitBracket(27, 4, 16, b6);
            il.Append(b6);
            il.Append(il.Create(OpCodes.Ldc_I4, 5));
            il.Append(il.Create(OpCodes.Stloc, vMaxTier));
            il.Append(il.Create(OpCodes.Ldc_I4, 16));
            il.Append(il.Create(OpCodes.Stloc, vMaxBranch));

            var retFalse = il.Create(OpCodes.Ldc_I4_0);
            il.Append(checkCaps); // ldarg.1 (tier)
            il.Append(il.Create(OpCodes.Ldloc, vMaxTier));
            il.Append(il.Create(OpCodes.Bgt, retFalse));
            il.Append(il.Create(OpCodes.Ldarg_0)); // branch
            il.Append(il.Create(OpCodes.Ldloc, vMaxBranch));
            il.Append(il.Create(OpCodes.Bgt, retFalse));

            il.Append(retTrue);
            il.Append(il.Create(OpCodes.Ret));
            il.Append(retFalse);
            il.Append(il.Create(OpCodes.Ret));

            body.OptimizeMacros();
            allowUnit.Body = body;
        }

        // 2. Add ComputerBotArmy.allowTowerByLevel(int branch, int tier)
        var allowTower = new MethodDefinition(
            "allowTowerByLevel",
            MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig,
            refs.BoolType);
        allowTower.Parameters.Add(new ParameterDefinition("branch", ParameterAttributes.None, refs.Int32Type));
        allowTower.Parameters.Add(new ParameterDefinition("tier", ParameterAttributes.None, refs.Int32Type));
        botArmyType.Methods.Add(allowTower);
        if (enhanced != null)
        {
            var body = new MethodBody(allowTower) { InitLocals = false };
            var il = body.GetILProcessor();
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldarg_1));
            il.Append(il.Create(OpCodes.Call, enhanced.ConfigAllowTowerByLevel));
            il.Append(il.Create(OpCodes.Ret));
            allowTower.Body = body;
        }
        else
        {
            var body = new MethodBody(allowTower) { InitLocals = true };
            var vLvl = new VariableDefinition(refs.Int32Type);
            var vMaxTier = new VariableDefinition(refs.Int32Type);
            var vMaxBranch = new VariableDefinition(refs.Int32Type);
            body.Variables.Add(vLvl);
            body.Variables.Add(vMaxTier);
            body.Variables.Add(vMaxBranch);

            var il = body.GetILProcessor();
            var retTrue = il.Create(OpCodes.Ldc_I4_1);
            var checkCaps = il.Create(OpCodes.Ldarg_1);

            il.Append(il.Create(OpCodes.Ldsfld, refs.SkirmishModeField));
            il.Append(il.Create(OpCodes.Brtrue, retTrue));

            il.Append(il.Create(OpCodes.Ldstr, "LastLevel"));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Call, refs.PlayerPrefsExtGetInt2));
            il.Append(il.Create(OpCodes.Stloc, vLvl));

            void EmitBracket(int upperLvl, int maxTier, int maxBranch, Instruction nextCheck)
            {
                il.Append(il.Create(OpCodes.Ldloc, vLvl));
                il.Append(il.Create(OpCodes.Ldc_I4, upperLvl));
                il.Append(il.Create(OpCodes.Bgt, nextCheck));
                il.Append(il.Create(OpCodes.Ldc_I4, maxTier));
                il.Append(il.Create(OpCodes.Stloc, vMaxTier));
                il.Append(il.Create(OpCodes.Ldc_I4, maxBranch));
                il.Append(il.Create(OpCodes.Stloc, vMaxBranch));
                il.Append(il.Create(OpCodes.Br, checkCaps));
            }

            var b2 = il.Create(OpCodes.Nop);
            var b3 = il.Create(OpCodes.Nop);
            var b4 = il.Create(OpCodes.Nop);
            var b5 = il.Create(OpCodes.Nop);

            EmitBracket(2, 0, 0, b2);
            il.Append(b2);
            EmitBracket(5, 1, 1, b3);
            il.Append(b3);
            EmitBracket(10, 2, 2, b4);
            il.Append(b4);
            EmitBracket(27, 3, 3, b5);
            il.Append(b5);
            il.Append(il.Create(OpCodes.Ldc_I4, 4));
            il.Append(il.Create(OpCodes.Stloc, vMaxTier));
            il.Append(il.Create(OpCodes.Ldc_I4, 3));
            il.Append(il.Create(OpCodes.Stloc, vMaxBranch));

            var retFalse = il.Create(OpCodes.Ldc_I4_0);
            il.Append(checkCaps);
            il.Append(il.Create(OpCodes.Ldloc, vMaxTier));
            il.Append(il.Create(OpCodes.Bgt, retFalse));
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldloc, vMaxBranch));
            il.Append(il.Create(OpCodes.Bgt, retFalse));

            il.Append(retTrue);
            il.Append(il.Create(OpCodes.Ret));
            il.Append(retFalse);
            il.Append(il.Create(OpCodes.Ret));

            body.OptimizeMacros();
            allowTower.Body = body;
        }

        // 3. ComputerBotArmy.getEnemyOpenedItemsK(): steady level budget, zero player mirroring
        var getEnemyK = FindMethod(botArmyType, "getEnemyOpenedItemsK", p => p.Count == 0);
        if (enhanced != null)
        {
            var body = new MethodBody(getEnemyK) { InitLocals = false };
            var il = body.GetILProcessor();
            il.Append(il.Create(OpCodes.Call, enhanced.ConfigGetBotEnemyK));
            il.Append(il.Create(OpCodes.Ret));
            getEnemyK.Body = body;
        }
        else
        {
            var body = new MethodBody(getEnemyK) { InitLocals = false };
            var il = body.GetILProcessor();
            var campaignLabel = il.Create(OpCodes.Ldstr, "LastLevel");

            // if (NetworkSolutionView.skirmishMode) return 1200;
            il.Append(il.Create(OpCodes.Ldsfld, refs.SkirmishModeField));
            il.Append(il.Create(OpCodes.Brfalse, campaignLabel));
            il.Append(il.Create(OpCodes.Ldc_I4, 1200));
            il.Append(il.Create(OpCodes.Ret));

            // return 220 + PlayerPrefsExt.GetInt("LastLevel", 1) * 55;
            il.Append(campaignLabel);
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Call, refs.PlayerPrefsExtGetInt2));
            il.Append(il.Create(OpCodes.Ldc_I4, 55));
            il.Append(il.Create(OpCodes.Mul));
            il.Append(il.Create(OpCodes.Ldc_I4, 220));
            il.Append(il.Create(OpCodes.Add));
            il.Append(il.Create(OpCodes.Ret));

            body.OptimizeMacros();
            getEnemyK.Body = body;
        }

        // 4. ComputerBotArmy.getUnitObjectForBuild(): remove `if (procValue > 70f) buildLock = null;`
        var getBuildObj = FindMethod(botArmyType, "getUnitObjectForBuild", p => p.Count == 0);
        EditBody(getBuildObj, (body, il) =>
        {
            var ins = body.Instructions;
            int idx = -1;
            for (int i = 0; i <= ins.Count - 6; i++)
            {
                if (ins[i].OpCode == OpCodes.Ldc_R4 && ins[i].Operand is float f && Math.Abs(f - 70f) < 0.01f
                    && ins[i + 1].OpCode == OpCodes.Ble
                    && IsLdargThis(ins[i + 2], body)
                    && ins[i + 3].OpCode == OpCodes.Ldnull
                    && ins[i + 4].OpCode == OpCodes.Stfld && ((FieldReference)ins[i + 4].Operand).Name == "buildLock")
                {
                    idx = i;
                    break;
                }
            }
            if (idx < 0)
            {
                throw new InvalidOperationException("ComputerBotArmy.getUnitObjectForBuild: procValue > 70f buildLock reset not found");
            }
            // Remove `ldarg.0; ldnull; stfld buildLock` and the `ldloc procValue; ldc.r4 70; ble` branch cleanly
            var loadProc = ins[idx - 1];
            if (loadProc.OpCode != OpCodes.Ldloc)
            {
                throw new InvalidOperationException("ComputerBotArmy.getUnitObjectForBuild: expected ldloc before ldc.r4 70");
            }
            var afterBlock = ins[idx + 5];
            RetargetBranches(body, loadProc, afterBlock);
            for (int k = 0; k < 6; k++)
            {
                il.Remove(ins[idx - 1]);
            }
        });

        // 5. ComputerBotArmy.canBuildUnit(int branch, int level)
        var canBuildUnit = FindMethod(botArmyType, "canBuildUnit", p => p.Count == 2);
        EditBody(canBuildUnit, (body, il) =>
        {
            var first = body.Instructions[0];
            // if (!allowUnitByLevel(branch, level)) return false;
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_1));
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_2));
            il.InsertBefore(first, il.Create(OpCodes.Call, allowUnit));
            il.InsertBefore(first, il.Create(OpCodes.Brtrue, first));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(first, il.Create(OpCodes.Ret));
        });

        // 6. ComputerBotArmy.checkUnitRestrictions(UnitDataBranchItem item)
        var checkRestr = FindMethod(botArmyType, "checkUnitRestrictions", p => p.Count == 1 && p[0].ParameterType.Name == "UnitDataBranchItem");
        var getUnitData = FindMethod(itemType, "getUnitData", p => p.Count == 0);
        var buBranchField = FindField(buType, "branch");
        var buLevelField = FindField(buType, "level");
        EditBody(checkRestr, (body, il) =>
        {
            var vBu = new VariableDefinition(buType);
            body.Variables.Add(vBu);
            var first = body.Instructions[0];
            // if ((bool)item) { var ud = item.getUnitData(); if (ud != null && !allowUnitByLevel(ud.branch, ud.level)) return false; }
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_1));
            il.InsertBefore(first, il.Create(OpCodes.Call, refs.UnityObjectOpImplicit));
            il.InsertBefore(first, il.Create(OpCodes.Brfalse, first));

            il.InsertBefore(first, il.Create(OpCodes.Ldarg_1));
            il.InsertBefore(first, il.Create(OpCodes.Callvirt, getUnitData));
            il.InsertBefore(first, il.Create(OpCodes.Stloc, vBu));
            il.InsertBefore(first, il.Create(OpCodes.Ldloc, vBu));
            il.InsertBefore(first, il.Create(OpCodes.Brfalse, first));

            il.InsertBefore(first, il.Create(OpCodes.Ldloc, vBu));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, buBranchField));
            il.InsertBefore(first, il.Create(OpCodes.Ldloc, vBu));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, buLevelField));
            il.InsertBefore(first, il.Create(OpCodes.Call, allowUnit));
            il.InsertBefore(first, il.Create(OpCodes.Brtrue, first));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(first, il.Create(OpCodes.Ret));
        });

        // 7. ComputerBotArmy.canUpgradeTo(TurretInfo unit)
        var canUpgradeTower = FindMethod(botArmyType, "canUpgradeTo", p => p.Count == 1 && p[0].ParameterType.Name == "TurretInfo");
        var tiBranchField = FindField(turretInfoType, "branch");
        var tiLevelField = FindField(turretInfoType, "level");
        EditBody(canUpgradeTower, (body, il) =>
        {
            var first = body.Instructions[0];
            // if (unit != null && !allowTowerByLevel(unit.branch, unit.level)) return false;
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_1));
            il.InsertBefore(first, il.Create(OpCodes.Brfalse, first));
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_1));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, tiBranchField));
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_1));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, tiLevelField));
            il.InsertBefore(first, il.Create(OpCodes.Call, allowTower));
            il.InsertBefore(first, il.Create(OpCodes.Brtrue, first));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(first, il.Create(OpCodes.Ret));
        });

        // 8. ComputerBotArmy.canBuild(int branch, int level, UnitDataBranchType type)
        var canBuild3 = FindMethod(botArmyType, "canBuild", p => p.Count == 3);
        EditBody(canBuild3, (body, il) =>
        {
            var first = body.Instructions[0];
            var checkTower = il.Create(OpCodes.Ldarg_3);

            // if (type == UnitDataBranchType.Unit (0) && !allowUnitByLevel(branch, level)) return false;
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_3));
            il.InsertBefore(first, il.Create(OpCodes.Brtrue, checkTower));
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_1));
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_2));
            il.InsertBefore(first, il.Create(OpCodes.Call, allowUnit));
            il.InsertBefore(first, il.Create(OpCodes.Brtrue, first));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(first, il.Create(OpCodes.Ret));

            // if (type == UnitDataBranchType.Tower (1) && !allowTowerByLevel(branch, level)) return false;
            il.InsertBefore(first, checkTower);
            il.InsertBefore(first, il.Create(OpCodes.Ldc_I4_1));
            il.InsertBefore(first, il.Create(OpCodes.Bne_Un, first));
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_1));
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_2));
            il.InsertBefore(first, il.Create(OpCodes.Call, allowTower));
            il.InsertBefore(first, il.Create(OpCodes.Brtrue, first));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(first, il.Create(OpCodes.Ret));
        });

        // 9. ComputerBotMain.UpdateHalf: calm decision cadence (live via FwwConfig or static 3.0f)
        var updateHalf = FindMethod(botMainType, "UpdateHalf", p => p.Count == 0);
        EditBody(updateHalf, (body, il) =>
        {
            var target = body.Instructions.FirstOrDefault(x =>
                x.OpCode == OpCodes.Ldc_R4 && x.Operand is float f && Math.Abs(f - 2f) < 0.01f)
                ?? throw new InvalidOperationException("ComputerBotMain.UpdateHalf: ldc.r4 2f interval not found");
            if (enhanced != null)
            {
                target.OpCode = OpCodes.Call;
                target.Operand = enhanced.ConfigGetBotTickInterval;
            }
            else
            {
                target.Operand = 3f;
            }
        });

        // 10. ComputerBotSpecial.DoDecision:
        //     Keep timed Effect1 wave, gate reactive castle-push spells via FwwConfig (or static L1-15).
        var specialDo = FindMethod(botSpecialType, "DoDecision", p => p.Count == 0);
        EditBody(specialDo, (body, il) =>
        {
            var ins = body.Instructions;
            // Anchor: right after `callvirt Players::castSpecialMagicRPCRaise(buildingMain, 1)` at IL_001e -> IL_0023
            Instruction? woodCheckStart = null;
            for (int i = 0; i < ins.Count - 2; i++)
            {
                if (IsIntConst(ins[i], 1)
                    && ins[i + 1].OpCode == OpCodes.Callvirt
                    && ((MethodReference)ins[i + 1].Operand).Name == "castSpecialMagicRPCRaise")
                {
                    woodCheckStart = ins[i + 2];
                    break;
                }
            }
            if (woodCheckStart == null)
            {
                throw new InvalidOperationException("ComputerBotSpecial.DoDecision: Effect1 cast anchor not found");
            }

            if (enhanced != null)
            {
                var gateStart = il.Create(OpCodes.Call, enhanced.ConfigAllowBotPanicSpells);
                RetargetBranches(body, woodCheckStart, gateStart);
                il.InsertBefore(woodCheckStart, gateStart);
                il.InsertBefore(woodCheckStart, il.Create(OpCodes.Brtrue, woodCheckStart));
                il.InsertBefore(woodCheckStart, il.Create(OpCodes.Ldc_I4_0));
                il.InsertBefore(woodCheckStart, il.Create(OpCodes.Ret));
            }
            else
            {
                // if (!NetworkSolutionView.skirmishMode && PlayerPrefsExt.GetInt("LastLevel", 1) <= 15) return false;
                var gateStart = il.Create(OpCodes.Ldsfld, refs.SkirmishModeField);
                RetargetBranches(body, woodCheckStart, gateStart);
                il.InsertBefore(woodCheckStart, gateStart);
                il.InsertBefore(woodCheckStart, il.Create(OpCodes.Brtrue, woodCheckStart));
                il.InsertBefore(woodCheckStart, il.Create(OpCodes.Ldstr, "LastLevel"));
                il.InsertBefore(woodCheckStart, il.Create(OpCodes.Ldc_I4_1));
                il.InsertBefore(woodCheckStart, il.Create(OpCodes.Call, refs.PlayerPrefsExtGetInt2));
                il.InsertBefore(woodCheckStart, il.Create(OpCodes.Ldc_I4, 15));
                il.InsertBefore(woodCheckStart, il.Create(OpCodes.Bgt, woodCheckStart));
                il.InsertBefore(woodCheckStart, il.Create(OpCodes.Ldc_I4_0));
                il.InsertBefore(woodCheckStart, il.Create(OpCodes.Ret));
            }
        });

        // 11. Players.addBonus(int playerId, PlayerResources cost):
        //     Cap Bot kill-bounty wood via FwwConfig.GetBotKillWoodCap() (or static 35). Human remains 100% vanilla.
        var addBonus = FindMethod(playersType, "addBonus", p => p.Count == 2);
        var playersIsBot = FindMethod(playersType, "isBot", p => p.Count == 1 && p[0].ParameterType.Name == "Int32");
        var playersGetMain = FindMethod(playersType, "getMain", p => p.Count == 1 && p[0].ParameterType.Name == "Int32");
        var pmResourcesField = FindField(playerMainType, "resources");
        var prGetWood = FindMethod(prType, "get_wood", p => p.Count == 0);
        var prCtor5 = FindMethod(prType, ".ctor", p => p.Count == 5);
        var prMining1 = FindMethod(prType, "mining", p => p.Count == 1 && p[0].ParameterType.Name == "PlayerResources");
        EditBody(addBonus, (body, il) =>
        {
            var vWood = new VariableDefinition(refs.Int32Type);
            var vCap = new VariableDefinition(refs.Int32Type);
            body.Variables.Add(vWood);
            body.Variables.Add(vCap);

            // Insert right after `if (playerId <= 0) return;` (IL_0007)
            var ins = body.Instructions;
            if (ins.Count < 4 || ins[2].OpCode != OpCodes.Ble)
            {
                throw new InvalidOperationException("Players.addBonus: unexpected prefix");
            }
            var humanStart = ins[3];
            var retIns = ins[ins.Count - 1];
            var capCheckDone = il.Create(OpCodes.Ldloc, vWood);

            il.InsertBefore(humanStart, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(humanStart, il.Create(OpCodes.Call, playersIsBot));
            il.InsertBefore(humanStart, il.Create(OpCodes.Brfalse, humanStart));

            il.InsertBefore(humanStart, il.Create(OpCodes.Ldarg_1));
            il.InsertBefore(humanStart, il.Create(OpCodes.Brfalse, retIns));

            il.InsertBefore(humanStart, il.Create(OpCodes.Ldarg_1));
            il.InsertBefore(humanStart, il.Create(OpCodes.Callvirt, prGetWood));
            il.InsertBefore(humanStart, il.Create(OpCodes.Stloc, vWood));

            if (enhanced != null)
            {
                il.InsertBefore(humanStart, il.Create(OpCodes.Call, enhanced.ConfigGetBotKillWoodCap));
            }
            else
            {
                il.InsertBefore(humanStart, il.Create(OpCodes.Ldc_I4, 35));
            }
            il.InsertBefore(humanStart, il.Create(OpCodes.Stloc, vCap));

            il.InsertBefore(humanStart, il.Create(OpCodes.Ldloc, vWood));
            il.InsertBefore(humanStart, il.Create(OpCodes.Ldloc, vCap));
            il.InsertBefore(humanStart, il.Create(OpCodes.Ble, capCheckDone));
            il.InsertBefore(humanStart, il.Create(OpCodes.Ldloc, vCap));
            il.InsertBefore(humanStart, il.Create(OpCodes.Stloc, vWood));

            il.InsertBefore(humanStart, capCheckDone);
            il.InsertBefore(humanStart, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(humanStart, il.Create(OpCodes.Ble, retIns));

            il.InsertBefore(humanStart, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(humanStart, il.Create(OpCodes.Call, playersGetMain));
            il.InsertBefore(humanStart, il.Create(OpCodes.Ldfld, pmResourcesField));
            il.InsertBefore(humanStart, il.Create(OpCodes.Ldloc, vWood));
            il.InsertBefore(humanStart, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(humanStart, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(humanStart, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(humanStart, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(humanStart, il.Create(OpCodes.Newobj, prCtor5));
            il.InsertBefore(humanStart, il.Create(OpCodes.Callvirt, prMining1));
            il.InsertBefore(humanStart, il.Create(OpCodes.Ret));
        });

        // 12. UnitMain.destroyRPC(bool): fix vanilla Bot self-kill bounty bug
        //     (`playerId != lastHitOwnerId || Players.isBot(lastHitOwnerId)` -> `playerId != lastHitOwnerId`)
        var destroyRpc = FindMethod(unitMainType, "destroyRPC", p => p.Count == 1);
        EditBody(destroyRpc, (body, il) =>
        {
            var ins = body.Instructions;
            // Find: bne.un callAddBonus; ldarg.0; ldfld lastHitOwnerId; call Players::isBot; ldc.i4.1; bne.un skipBonus
            int idx = -1;
            for (int i = 0; i <= ins.Count - 7; i++)
            {
                if (ins[i].OpCode == OpCodes.Bne_Un
                    && IsLdargThis(ins[i + 1], body)
                    && ins[i + 2].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 2].Operand).Name == "lastHitOwnerId"
                    && ins[i + 3].OpCode == OpCodes.Call && ((MethodReference)ins[i + 3].Operand).Name == "isBot"
                    && IsIntConst(ins[i + 4], 1)
                    && ins[i + 5].OpCode == OpCodes.Bne_Un)
                {
                    idx = i;
                    break;
                }
            }
            if (idx < 0)
            {
                throw new InvalidOperationException("UnitMain.destroyRPC: Players.isBot(lastHitOwnerId) self-kill bonus pattern not found");
            }
            var skipBonus = (Instruction)ins[idx + 5].Operand;
            // Change `bne.un callAddBonus` -> `beq skipBonus` and remove the 5 `Players.isBot` instructions!
            ins[idx].OpCode = OpCodes.Beq;
            ins[idx].Operand = skipBonus;
            for (int k = 0; k < 5; k++)
            {
                il.Remove(ins[idx + 1]);
            }
        });
    }

    // =========================================================================
    // Module F: First Wood War: Remastered (FwwEnhanced.dll thin bootstrap hooks)
    // =========================================================================

    private static void PatchRemasteredBootstrap(ModuleDefinition module, FwwEnhancedRefs enhanced)
    {
        var mainLoaderStart = FindMethod(module, "MainLoader", "Start", p => p.Count == 0);
        EditBody(mainLoaderStart, (body, il) =>
        {
            var ret = body.Instructions[body.Instructions.Count - 1];
            if (ret.OpCode != OpCodes.Ret)
            {
                throw new InvalidOperationException("MainLoader.Start: expected final Ret");
            }
            var callIns = il.Create(OpCodes.Call, enhanced.RuntimeEnsureInit);
            RetargetBranches(body, ret, callIns);
            il.InsertBefore(ret, callIns);
        });

        var appAwake = FindMethod(module, "App", "Awake", p => p.Count == 0);
        EditBody(appAwake, (body, il) =>
        {
            var ret = body.Instructions[body.Instructions.Count - 1];
            if (ret.OpCode != OpCodes.Ret)
            {
                throw new InvalidOperationException("App.Awake: expected final Ret");
            }
            var callIns = il.Create(OpCodes.Call, enhanced.RuntimeEnsureInit);
            RetargetBranches(body, ret, callIns);
            il.InsertBefore(ret, callIns);
        });

        // Faz 1: Extended speed cycle (x0.5 / x1 / x2 / x3 / x4) synced with native speed button
        var toggleSpeed = FindMethod(module, "App", "toggleSpeed", p => p.Count == 0);
        {
            var body = new MethodBody(toggleSpeed) { InitLocals = false };
            var il = body.GetILProcessor();
            il.Append(il.Create(OpCodes.Call, enhanced.SpeedToggle));
            il.Append(il.Create(OpCodes.Ret));
            toggleSpeed.Body = body;
        }
    }

    private static void PatchRemasteredCombatHooks(ModuleDefinition module, FwwEnhancedRefs enhanced)
    {
        var umType = FindType(module, "UnitMain");

        // 1. UnitMain.onCreate(int, BuildingUnit): notify FwwCombatHooks.OnUnitCreated(this) before final ret
        var onCreate = FindMethod(umType, "onCreate", p => p.Count == 2);
        EditBody(onCreate, (body, il) =>
        {
            var ret = body.Instructions[body.Instructions.Count - 1];
            if (ret.OpCode != OpCodes.Ret)
                throw new InvalidOperationException("UnitMain.onCreate: expected final Ret");
            var ld = il.Create(OpCodes.Ldarg_0);
            RetargetBranches(body, ret, ld);
            il.InsertBefore(ret, ld);
            il.InsertBefore(ret, il.Create(OpCodes.Call, enhanced.CombatOnUnitCreated));
        });

        // 2. UnitMain.getDamage(): multiply return value by FwwCombatHooks.GetDamageMultiplier(this)
        var getDamage = FindMethod(umType, "getDamage", p => p.Count == 0);
        EditBody(getDamage, (body, il) =>
        {
            var ret = body.Instructions[body.Instructions.Count - 1];
            if (ret.OpCode != OpCodes.Ret)
                throw new InvalidOperationException("UnitMain.getDamage: expected final Ret");
            var ld = il.Create(OpCodes.Ldarg_0);
            RetargetBranches(body, ret, ld);
            il.InsertBefore(ret, ld);
            il.InsertBefore(ret, il.Create(OpCodes.Call, enhanced.CombatGetDamageMult));
            il.InsertBefore(ret, il.Create(OpCodes.Mul));
        });

        // 3. UnitMain.getSpeed(): multiply return value by FwwCombatHooks.GetSpeedMultiplier(this)
        var getSpeed = FindMethod(umType, "getSpeed", p => p.Count == 0);
        EditBody(getSpeed, (body, il) =>
        {
            var ret = body.Instructions[body.Instructions.Count - 1];
            if (ret.OpCode != OpCodes.Ret)
                throw new InvalidOperationException("UnitMain.getSpeed: expected final Ret");
            var ld = il.Create(OpCodes.Ldarg_0);
            RetargetBranches(body, ret, ld);
            il.InsertBefore(ret, ld);
            il.InsertBefore(ret, il.Create(OpCodes.Call, enhanced.CombatGetSpeedMult));
            il.InsertBefore(ret, il.Create(OpCodes.Mul));
        });

        // 4. UnitMain.OnHit(StorageUnit, float, string, float):
        //    Right before `this.unit.health.hit(hitDamage)`, run `hitDamage = FwwCombatHooks.OnUnitPreHit(this, hitDamage, spec);`
        var onHit = FindMethod(umType, "OnHit", p => p.Count == 4);
        EditBody(onHit, (body, il) =>
        {
            var ins = body.Instructions;
            int hitIdx = -1;
            for (int i = 0; i < ins.Count; i++)
            {
                if (ins[i].OpCode == OpCodes.Callvirt
                    && ins[i].Operand is MethodReference mr
                    && mr.DeclaringType.Name == "BuildingUnitHealth"
                    && mr.Name == "hit")
                {
                    hitIdx = i;
                    break;
                }
            }
            if (hitIdx < 4)
                throw new InvalidOperationException("UnitMain.OnHit: BuildingUnitHealth.hit call not found");

            // Anchor at `ldarg 0` of `this.unit.health.hit(hitDamage)` (4 instructions before callvirt)
            int anchorIdx = hitIdx - 4;
            if (!IsLdargThis(ins[anchorIdx], body))
                throw new InvalidOperationException("UnitMain.OnHit: expected ldarg.0 before unit.health.hit");

            var anchor = ins[anchorIdx];
            var hookStart = il.Create(OpCodes.Ldarg_0);
            RetargetBranches(body, anchor, hookStart);

            il.InsertBefore(anchor, hookStart);
            il.InsertBefore(anchor, il.Create(OpCodes.Ldarg, onHit.Parameters[1])); // hitDamage
            il.InsertBefore(anchor, il.Create(OpCodes.Ldarg, onHit.Parameters[2])); // spec
            il.InsertBefore(anchor, il.Create(OpCodes.Call, enhanced.CombatOnUnitPreHit));
            il.InsertBefore(anchor, il.Create(OpCodes.Starg, onHit.Parameters[1]));
        });

        // 5. UnitMain.destroyRPC(bool): notify FwwCombatHooks.OnUnitDestroyed(this) right after GlobalEvents.OnUnitDie
        var destroyRpc = FindMethod(umType, "destroyRPC", p => p.Count == 1);
        EditBody(destroyRpc, (body, il) =>
        {
            var dieCall = body.Instructions.FirstOrDefault(x =>
                x.OpCode == OpCodes.Call
                && x.Operand is MethodReference mr
                && mr.DeclaringType.Name == "GlobalEvents"
                && mr.Name == "OnUnitDie")
                ?? throw new InvalidOperationException("UnitMain.destroyRPC: GlobalEvents.OnUnitDie call not found");

            var afterDie = dieCall.Next
                ?? throw new InvalidOperationException("UnitMain.destroyRPC: unexpected end after OnUnitDie");
            il.InsertBefore(afterDie, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(afterDie, il.Create(OpCodes.Call, enhanced.CombatOnUnitDestroyed));
        });

        // 6. Players.castSpecialMagicRPC(int playerId, int index):
        //    When FwwCombatHooks.ShouldRenewSpell(playerId) is true (strictly player-only), skip specialMagicUsed++
        //    and off-screen button slide so player spells recharge cleanly via BuildingMain.Update()!
        var playersType = FindType(module, "Players");
        var castRpc = FindMethod(playersType, "castSpecialMagicRPC", p => p.Count == 2);
        EditBody(castRpc, (body, il) =>
        {
            var ins = body.Instructions;
            int valuesStoreIdx = -1;
            int castCallIdx = -1;
            for (int i = 0; i < ins.Count; i++)
            {
                if (valuesStoreIdx < 0 && ins[i].OpCode == OpCodes.Stelem_R4)
                {
                    valuesStoreIdx = i;
                }
                if (ins[i].OpCode == OpCodes.Callvirt
                    && ins[i].Operand is MethodReference mr
                    && mr.DeclaringType.Name == "BuildingMain"
                    && mr.Name == "castSpecialMagic")
                {
                    castCallIdx = i;
                    break;
                }
            }
            if (valuesStoreIdx < 0 || castCallIdx < 3)
                throw new InvalidOperationException("Players.castSpecialMagicRPC: expected anchors not found");

            // Anchor A: right after `buildingMain.specialMagicValues[index] = 0f;`
            var afterValuesStore = ins[valuesStoreIdx + 1];
            // Anchor B: `ldloc buildingMain` before `ldarg.1; ldarg.2; callvirt BuildingMain::castSpecialMagic`
            var beforeCastCall = ins[castCallIdx - 3];

            var checkStart = il.Create(OpCodes.Ldarg_1);
            RetargetBranches(body, afterValuesStore, checkStart);
            il.InsertBefore(afterValuesStore, checkStart);
            il.InsertBefore(afterValuesStore, il.Create(OpCodes.Call, enhanced.CombatShouldRenewSpell));
            il.InsertBefore(afterValuesStore, il.Create(OpCodes.Brtrue, beforeCastCall));
        });
    }

    // =========================================================================
    // Helpers & Unity 4 Reference Resolution (Zero .NET 8 BCL Leakage)
    // =========================================================================

    private static void EmitSetRawGold(ILProcessor il, Instruction before, Unity4Refs refs, int nutsAmount)
    {
        il.InsertBefore(before, il.Create(OpCodes.Ldsfld, refs.ServiceUserField));
        il.InsertBefore(before, il.Create(OpCodes.Ldfld, refs.UserPropertiesField));
        il.InsertBefore(before, il.Create(OpCodes.Ldsfld, refs.ServiceUserField));
        il.InsertBefore(before, il.Create(OpCodes.Ldfld, refs.UserSlotIdField));
        il.InsertBefore(before, il.Create(OpCodes.Ldstr, "ResourcesGold"));
        il.InsertBefore(before, il.Create(OpCodes.Ldc_R8, (double)nutsAmount));
        il.InsertBefore(before, il.Create(OpCodes.Callvirt, refs.PropertiesSetRawValue));
    }

    internal static bool IsIntConst(Instruction ins, int expected)
    {
        return ins.OpCode.Code switch
        {
            Code.Ldc_I4_M1 => expected == -1,
            Code.Ldc_I4_0 => expected == 0,
            Code.Ldc_I4_1 => expected == 1,
            Code.Ldc_I4_2 => expected == 2,
            Code.Ldc_I4_3 => expected == 3,
            Code.Ldc_I4_4 => expected == 4,
            Code.Ldc_I4_5 => expected == 5,
            Code.Ldc_I4_6 => expected == 6,
            Code.Ldc_I4_7 => expected == 7,
            Code.Ldc_I4_8 => expected == 8,
            Code.Ldc_I4_S => ins.Operand is sbyte sb && sb == expected,
            Code.Ldc_I4 => ins.Operand is int iv && iv == expected,
            _ => false,
        };
    }

    internal static bool IsLdargThis(Instruction ins, MethodBody body)
    {
        if (ins.OpCode == OpCodes.Ldarg_0)
            return true;
        return ins.OpCode == OpCodes.Ldarg && ReferenceEquals(ins.Operand, body.ThisParameter);
    }

    internal static void EditBody(MethodDefinition method, Action<MethodBody, ILProcessor> action)
    {
        var body = method.Body;
        body.SimplifyMacros();
        var il = body.GetILProcessor();
        action(body, il);
        body.OptimizeMacros();
    }

    internal static void RetargetBranches(MethodBody body, Instruction oldTarget, Instruction newTarget)
    {
        foreach (var ins in body.Instructions)
        {
            if (ins.Operand == oldTarget)
            {
                ins.Operand = newTarget;
            }
            else if (ins.Operand is Instruction[] targets)
            {
                for (int i = 0; i < targets.Length; i++)
                {
                    if (targets[i] == oldTarget)
                    {
                        targets[i] = newTarget;
                    }
                }
            }
        }
    }

    internal static TypeDefinition FindType(ModuleDefinition module, string typeName) =>
        module.Types.FirstOrDefault(t => t.Name == typeName)
        ?? throw new InvalidOperationException($"Type not found: {typeName}");

    internal static TypeDefinition FindTypeFull(ModuleDefinition module, string fullName) =>
        module.GetType(fullName)
        ?? throw new InvalidOperationException($"Type not found: {fullName}");

    internal static FieldDefinition FindField(TypeDefinition type, string fieldName) =>
        type.Fields.FirstOrDefault(f => f.Name == fieldName)
        ?? throw new InvalidOperationException($"Field not found: {type.FullName}.{fieldName}");

    internal static MethodDefinition FindMethod(
        ModuleDefinition module,
        string typeName,
        string methodName,
        Func<Mono.Collections.Generic.Collection<ParameterDefinition>, bool> paramPredicate) =>
        FindMethod(FindType(module, typeName), methodName, paramPredicate);

    internal static MethodDefinition FindMethod(
        TypeDefinition type,
        string methodName,
        Func<Mono.Collections.Generic.Collection<ParameterDefinition>, bool> paramPredicate)
    {
        var matches = type.Methods.Where(m => m.Name == methodName && paramPredicate(m.Parameters)).ToList();
        if (matches.Count != 1)
        {
            throw new InvalidOperationException(
                $"Expected exactly 1 method match for {type.FullName}.{methodName}, found {matches.Count}");
        }
        return matches[0];
    }

    internal static void VerifyUnity4AssemblyHygiene(ModuleDefinition module)
    {
        string[] forbidden = ["System.Private.CoreLib", "System.Runtime", "netstandard"];
        foreach (var aref in module.AssemblyReferences)
        {
            if (forbidden.Any(f => aref.Name.Equals(f, StringComparison.OrdinalIgnoreCase)))
            {
                throw new InvalidOperationException(
                    $"ABORT: Forbidden modern .NET assembly reference leaked into Unity 4 DLL: {aref.FullName}");
            }
        }
    }

    private sealed class Unity4Refs
    {
        public FieldReference ServiceUserField { get; }
        public FieldReference UserSlotIdField { get; }
        public FieldReference UserPropertiesField { get; }
        public MethodReference PropertiesGetValue { get; }
        public MethodReference PropertiesSetRawValue { get; }
        public MethodReference StringOpEquality { get; }
        public MethodReference StringStartsWith { get; }
        public TypeReference VoidType { get; }
        public TypeReference BoolType { get; }
        public TypeReference Int32Type { get; }
        public TypeReference ArrayListType { get; }
        public MethodReference ArrayListCtor { get; }
        public MethodReference ArrayListAdd { get; }
        public MethodReference ArrayListContains { get; }
        public MethodReference ArrayListGetCount { get; }
        public MethodReference ArrayListGetItem { get; }
        public MethodReference ArrayGetLength { get; }
        public MethodReference UnityObjectOpImplicit { get; }
        public MethodReference PlayerPrefsExtGetInt2 { get; }
        public FieldReference SkirmishModeField { get; }

        public Unity4Refs(ModuleDefinition targetModule)
        {
            var resolver = targetModule.AssemblyResolver;

            var firstpassRef = targetModule.AssemblyReferences.FirstOrDefault(r => r.Name == "Assembly-CSharp-firstpass")
                ?? throw new InvalidOperationException("Assembly-CSharp-firstpass reference missing");
            var firstpassAsm = resolver.Resolve(firstpassRef);
            var fpMod = firstpassAsm.MainModule;

            var serviceType = fpMod.GetType("MEService.Service")
                ?? throw new InvalidOperationException("MEService.Service not found in Assembly-CSharp-firstpass");
            var userType = fpMod.GetType("MEService.User")
                ?? throw new InvalidOperationException("MEService.User not found in Assembly-CSharp-firstpass");
            var propsType = userType.NestedTypes.FirstOrDefault(t => t.Name == "Properties")
                ?? throw new InvalidOperationException("MEService.User/Properties not found");

            ServiceUserField = targetModule.ImportReference(
                serviceType.Fields.Single(f => f.Name == "user"));
            UserSlotIdField = targetModule.ImportReference(
                userType.Fields.Single(f => f.Name == "slotId"));
            UserPropertiesField = targetModule.ImportReference(
                userType.Fields.Single(f => f.Name == "properties"));

            PropertiesGetValue = targetModule.ImportReference(
                propsType.Methods.Single(m => m.Name == "getValue" && m.Parameters.Count == 1 && m.Parameters[0].ParameterType.Name == "String"));
            PropertiesSetRawValue = targetModule.ImportReference(
                propsType.Methods.Single(m => m.Name == "setRawValue"
                    && m.Parameters.Count == 3
                    && m.Parameters[0].ParameterType.Name == "UInt32"
                    && m.Parameters[1].ParameterType.Name == "String"
                    && m.Parameters[2].ParameterType.Name == "Double"));

            var ppExtType = fpMod.GetType("PlayerPrefsExt")
                ?? throw new InvalidOperationException("PlayerPrefsExt not found in Assembly-CSharp-firstpass");
            PlayerPrefsExtGetInt2 = targetModule.ImportReference(
                ppExtType.Methods.Single(m => m.Name == "GetInt"
                    && m.Parameters.Count == 2
                    && m.Parameters[0].ParameterType.Name == "String"
                    && m.Parameters[1].ParameterType.Name == "Int32"));

            var nsvType = fpMod.GetType("NetworkSolutionView")
                ?? throw new InvalidOperationException("NetworkSolutionView not found in Assembly-CSharp-firstpass");
            SkirmishModeField = targetModule.ImportReference(
                nsvType.Fields.Single(f => f.Name == "skirmishMode"));

            var mscorlibRef = targetModule.AssemblyReferences.FirstOrDefault(r => r.Name == "mscorlib")
                ?? throw new InvalidOperationException("mscorlib reference missing");
            var mscorlibMod = resolver.Resolve(mscorlibRef).MainModule;
            var stringType = mscorlibMod.GetType("System.String")
                ?? throw new InvalidOperationException("System.String not found in Unity 4 mscorlib");

            StringOpEquality = targetModule.ImportReference(
                stringType.Methods.Single(m => m.Name == "op_Equality"
                    && m.Parameters.Count == 2
                    && m.Parameters[0].ParameterType.Name == "String"
                    && m.Parameters[1].ParameterType.Name == "String"));
            StringStartsWith = targetModule.ImportReference(
                stringType.Methods.Single(m => m.Name == "StartsWith"
                    && m.Parameters.Count == 1
                    && m.Parameters[0].ParameterType.Name == "String"));

            VoidType = targetModule.TypeSystem.Void;
            BoolType = targetModule.TypeSystem.Boolean;
            Int32Type = targetModule.TypeSystem.Int32;

            var arrayListType = mscorlibMod.GetType("System.Collections.ArrayList")
                ?? throw new InvalidOperationException("System.Collections.ArrayList not found in Unity 4 mscorlib");
            ArrayListType = targetModule.ImportReference(arrayListType);
            ArrayListCtor = targetModule.ImportReference(
                arrayListType.Methods.Single(m => m.Name == ".ctor" && m.Parameters.Count == 0));
            ArrayListAdd = targetModule.ImportReference(
                arrayListType.Methods.Single(m => m.Name == "Add" && m.Parameters.Count == 1));
            ArrayListContains = targetModule.ImportReference(
                arrayListType.Methods.Single(m => m.Name == "Contains" && m.Parameters.Count == 1));
            ArrayListGetCount = targetModule.ImportReference(
                arrayListType.Methods.Single(m => m.Name == "get_Count" && m.Parameters.Count == 0));
            ArrayListGetItem = targetModule.ImportReference(
                arrayListType.Methods.Single(m => m.Name == "get_Item" && m.Parameters.Count == 1 && m.Parameters[0].ParameterType.Name == "Int32"));

            var arrayType = mscorlibMod.GetType("System.Array")
                ?? throw new InvalidOperationException("System.Array not found in Unity 4 mscorlib");
            ArrayGetLength = targetModule.ImportReference(
                arrayType.Methods.Single(m => m.Name == "get_Length" && m.Parameters.Count == 0));

            var unityRef = targetModule.AssemblyReferences.FirstOrDefault(r => r.Name == "UnityEngine")
                ?? throw new InvalidOperationException("UnityEngine reference missing");
            var unityObjRef = new TypeReference("UnityEngine", "Object", targetModule, unityRef);
            var opImplicit = new MethodReference("op_Implicit", targetModule.TypeSystem.Boolean, unityObjRef)
            {
                HasThis = false,
            };
            opImplicit.Parameters.Add(new ParameterDefinition(unityObjRef));
            UnityObjectOpImplicit = opImplicit;
        }
    }

    private sealed class FwwEnhancedRefs
    {
        public MethodReference RuntimeEnsureInit { get; }
        public MethodReference SpeedToggle { get; }
        public MethodReference ConfigAllowUnitByLevel { get; }
        public MethodReference ConfigAllowTowerByLevel { get; }
        public MethodReference ConfigGetBotEnemyK { get; }
        public MethodReference ConfigGetBotTickInterval { get; }
        public MethodReference ConfigAllowBotPanicSpells { get; }
        public MethodReference ConfigGetBotKillWoodCap { get; }
        public MethodReference CombatOnUnitCreated { get; }
        public MethodReference CombatGetDamageMult { get; }
        public MethodReference CombatGetSpeedMult { get; }
        public MethodReference CombatOnUnitPreHit { get; }
        public MethodReference CombatOnUnitDestroyed { get; }
        public MethodReference CombatShouldRenewSpell { get; }

        public FwwEnhancedRefs(ModuleDefinition targetModule)
        {
            var fwwRef = new AssemblyNameReference("FwwEnhanced", new Version(0, 0, 0, 0));
            var fwwAsm = targetModule.AssemblyResolver.Resolve(fwwRef)
                ?? throw new InvalidOperationException("FwwEnhanced.dll could not be resolved from refs dir");
            var fwwMod = fwwAsm.MainModule;

            var runtimeType = fwwMod.GetType("FwwEnhanced.FwwRuntime")
                ?? throw new InvalidOperationException("FwwEnhanced.FwwRuntime not found in FwwEnhanced.dll");
            var speedType = fwwMod.GetType("FwwEnhanced.FwwSpeedController")
                ?? throw new InvalidOperationException("FwwEnhanced.FwwSpeedController not found in FwwEnhanced.dll");
            var configType = fwwMod.GetType("FwwEnhanced.FwwConfig")
                ?? throw new InvalidOperationException("FwwEnhanced.FwwConfig not found in FwwEnhanced.dll");
            var combatType = fwwMod.GetType("FwwEnhanced.FwwCombatHooks")
                ?? throw new InvalidOperationException("FwwEnhanced.FwwCombatHooks not found in FwwEnhanced.dll");

            RuntimeEnsureInit = targetModule.ImportReference(
                runtimeType.Methods.Single(m => m.Name == "EnsureInit" && m.Parameters.Count == 0));
            SpeedToggle = targetModule.ImportReference(
                speedType.Methods.Single(m => m.Name == "ToggleSpeed" && m.Parameters.Count == 0));

            ConfigAllowUnitByLevel = targetModule.ImportReference(
                configType.Methods.Single(m => m.Name == "AllowUnitByLevel" && m.Parameters.Count == 2));
            ConfigAllowTowerByLevel = targetModule.ImportReference(
                configType.Methods.Single(m => m.Name == "AllowTowerByLevel" && m.Parameters.Count == 2));
            ConfigGetBotEnemyK = targetModule.ImportReference(
                configType.Methods.Single(m => m.Name == "GetBotEnemyK" && m.Parameters.Count == 0));
            ConfigGetBotTickInterval = targetModule.ImportReference(
                configType.Methods.Single(m => m.Name == "GetBotTickInterval" && m.Parameters.Count == 0));
            ConfigAllowBotPanicSpells = targetModule.ImportReference(
                configType.Methods.Single(m => m.Name == "AllowBotPanicSpells" && m.Parameters.Count == 0));
            ConfigGetBotKillWoodCap = targetModule.ImportReference(
                configType.Methods.Single(m => m.Name == "GetBotKillWoodCap" && m.Parameters.Count == 0));

            CombatOnUnitCreated = MakeFwwStaticMethod(targetModule, fwwRef, "FwwEnhanced", "FwwCombatHooks", "OnUnitCreated", targetModule.TypeSystem.Void, FindType(targetModule, "UnitMain"));
            CombatGetDamageMult = MakeFwwStaticMethod(targetModule, fwwRef, "FwwEnhanced", "FwwCombatHooks", "GetDamageMultiplier", targetModule.TypeSystem.Single, FindType(targetModule, "UnitMain"));
            CombatGetSpeedMult = MakeFwwStaticMethod(targetModule, fwwRef, "FwwEnhanced", "FwwCombatHooks", "GetSpeedMultiplier", targetModule.TypeSystem.Single, FindType(targetModule, "UnitMain"));
            CombatOnUnitPreHit = MakeFwwStaticMethod(targetModule, fwwRef, "FwwEnhanced", "FwwCombatHooks", "OnUnitPreHit", targetModule.TypeSystem.Single, FindType(targetModule, "UnitMain"), targetModule.TypeSystem.Single, targetModule.TypeSystem.String);
            CombatOnUnitDestroyed = MakeFwwStaticMethod(targetModule, fwwRef, "FwwEnhanced", "FwwCombatHooks", "OnUnitDestroyed", targetModule.TypeSystem.Void, FindType(targetModule, "UnitMain"));
            CombatShouldRenewSpell = targetModule.ImportReference(
                combatType.Methods.Single(m => m.Name == "ShouldRenewSpell" && m.Parameters.Count == 1));
        }

        private static MethodReference MakeFwwStaticMethod(
            ModuleDefinition targetModule,
            AssemblyNameReference fwwRef,
            string ns,
            string typeName,
            string methodName,
            TypeReference returnType,
            params TypeReference[] paramTypes)
        {
            var existingRef = targetModule.AssemblyReferences.FirstOrDefault(r => r.Name == fwwRef.Name);
            if (existingRef == null)
            {
                existingRef = new AssemblyNameReference(fwwRef.Name, fwwRef.Version);
                targetModule.AssemblyReferences.Add(existingRef);
            }
            var declType = new TypeReference(ns, typeName, targetModule, existingRef);
            var mr = new MethodReference(methodName, returnType, declType) { HasThis = false };
            foreach (var pt in paramTypes)
            {
                mr.Parameters.Add(new ParameterDefinition(pt));
            }
            return mr;
        }
    }
}
