using Mono.Cecil;
using Mono.Cecil.Cil;
using Mono.Cecil.Rocks;

namespace ModPatcher;

/// <summary>
/// Verified root-cause bugfixes for Assembly-UnityScript.dll (Unity 4 / Mono 2.0).
/// Strictly zero changes to any ComputerBot* class; removes 4 vanilla Bot->Player1 skill leaks
/// and fixes UnitsPull aura contamination from Human units to Bot units.
/// </summary>
internal static class BugfixPatches
{
    public static List<string> ApplyUnityScriptFixes(ModuleDefinition module, ModProfile profile)
    {
        var patched = new List<string>();
        var fixes = profile.BugFixes;
        var refs = new UnityScriptBugRefs(module);

        if (fixes.CombatUnitsAndAuras)
        {
            PatchSpecialItemConfigGetUnit(module);
            patched.Add("SpecialItemConfig.getUnit");

            PatchUnitMainReset(module, refs);
            patched.Add("UnitMain.reset");

            PatchUnitMainGetDamage(module);
            patched.Add("UnitMain.getDamage");

            PatchUnitMainGetSpeedRemoveBotBorrow(module);
            patched.Add("UnitMain.getSpeed");

            PatchUnitMainOnCreateRemoveBotBorrow(module);
            patched.Add("UnitMain.onCreate");

            PatchUnitMainHitTrebuchetGuard(module);
            patched.Add("UnitMain.hit");

            PatchUnitMainHealingRadius(module, refs);
            patched.Add("UnitMain.healingRadius");

            PatchUnitMainDestroyRpcWorkerVillageNull(module, refs);
            patched.Add("UnitMain.destroyRPC");

            PatchUnitAuraUpdate(module, refs);
            patched.Add("UnitAura.Update");

            PatchUnitInstanceOnCreate(module, refs);
            patched.Add("UnitInstance.onCreate");

            PatchUnitInstanceUpdateAura(module, refs);
            patched.Add("UnitInstance.updateAura");

            PatchUnitInstanceUpdateTtl(module);
            patched.Add("UnitInstance.Update");

            PatchTrebuchetBulletSlotSync(module, "onInitUser");
            patched.Add("Trebuchet.onInitUser");

            PatchTrebuchetBulletSlotSync(module, "onRegisterUser");
            patched.Add("Trebuchet.onRegisterUser");

            PatchTrebuchetOnHit(module, refs);
            patched.Add("Trebuchet.OnHit");

            PatchPlayerMainInitRemoveBotBorrow(module);
            patched.Add("PlayerMain.init");

            PatchPlayerMainChooseTurret(module);
            patched.Add("PlayerMain/$_chooseTurret$1617/$.MoveNext");

            PatchPlayerMainHideTurretWindow(module);
            patched.Add("PlayerMain/$_hideTurretWindow$1637/$.MoveNext");

            PatchPlayerMainUpgradeTowerNullGuard(module, refs);
            patched.Add("PlayerMain/$upgradeTower$1653/$.MoveNext");

            PatchPlayerMainBuildTurretRpcNullGuard(module, refs);
            patched.Add("PlayerMain.buildTurretRPC");

            PatchPlayerMainVillageBuildWindowUpdate(module);
            patched.Add("PlayerMain.villageBuildWindowUpdate");

            PatchPlayerMainTurretUpgradeWindowUpdate(module);
            patched.Add("PlayerMain.turretUpgradeWindowUpdate");

            PatchBulletResetCancelInvoke(module, refs);
            patched.Add("Bullet.Reset");

            PatchBulletHitObjectBranchLevel(module);
            patched.Add("Bullet.hitObject");

            PatchVillageMainUpgradeVillageRpc(module);
            patched.Add("VillageMain.upgradeVillageRPC");

            PatchGlobalEventsOnUnitDie(module, refs);
            patched.Add("GlobalEvents.OnUnitDie");

            PatchUnitDataBranchItemAddUnit(module, refs);
            patched.Add("UnitDataBranchItem.addUnit");

            PatchUnitDataBranchItemDeleteUnit(module, refs);
            patched.Add("UnitDataBranchItem.deleteUnit");

            PatchUnitDataBranchItemGetUnitCount(module, refs);
            patched.Add("UnitDataBranchItem.getUnitCount");
        }

        if (fixes.MenuUpgradesAndUi)
        {
            PatchLocalizationChangeChooseLanguage(module, refs);
            patched.Add("LocalizationChange/$ChooseLanguage$2094/$.MoveNext");

            PatchInGameSubmenuShowHide(module, refs, "show");
            patched.Add("InGameSubmenu.show");

            PatchInGameSubmenuShowHide(module, refs, "hide");
            patched.Add("InGameSubmenu.hide");

            PatchInGameSubmenuUpdate(module);
            patched.Add("InGameSubmenu.Update");

            PatchServerShortCircuit(module);
            patched.Add("Server/$checkConfig$1814/$.MoveNext");
            patched.Add("Server.checkOffers");
            patched.Add("Server.checkBullets");
            patched.Add("Server.checkSales");
            patched.Add("Server.checkTime");

            PatchMainLoaderLoadMenu(module);
            patched.Add("MainLoader/$loadMenu$2223/$.MoveNext");

            PatchMainLoaderOnServiceInited(module, refs);
            patched.Add("MainLoader.OnServiceInited");

            PatchMainLoaderOnSlotCreated(module, refs);
            patched.Add("MainLoader.onSlotCreated");

            PatchMainLoaderOnGameCenterAuth(module, refs);
            patched.Add("MainLoader.onGameCenterAuth");

            PatchShopMainOnEnabledSkipGoogleIab(module);
            patched.Add("ShopMain.OnEnabled");

            PatchShopMainBuyItemBillingGuard(module);
            patched.Add("ShopMain.buyItem(int, string)");

            PatchUpgradesSpecialOnHide(module, refs);
            patched.Add("UpgradesSpecial.OnHide");

            PatchUpgradesSpecialBuySpecialItem(module);
            patched.Add("UpgradesSpecial.buySpecialItem");

            PatchUpgradesSpecialOnRegisterUser(module, refs);
            patched.Add("UpgradesSpecial.onRegisterUser");

            PatchUpgradesPlatformUnitBuyUnitDo(module);
            patched.Add("UpgradesPlatformUnit.BuyUnitDo(PlayerResources)");

            PatchUpgradesPlatformUnitOnShowDeadlock(module, refs);
            patched.Add("UpgradesPlatformUnit/$OnShow$2069/$.MoveNext");

            PatchUpgradesMainBranchSelectGuard(module, "branchSelectNext");
            patched.Add("UpgradesMain.branchSelectNext");

            PatchUpgradesMainBranchSelectGuard(module, "branchSelectPrev");
            patched.Add("UpgradesMain.branchSelectPrev");

            PatchMenuPointsCenterToMap(module, refs);
            patched.Add("MenuPoints.centerToMap");

            PatchMenuPointsShowPointNew(module, refs);
            patched.Add("MenuPoints.showPointNew");

            AddSkillItemOnDisable(module);
            patched.Add("SkillItem.OnDisable(added)");

            PatchResolutionsExtGetHeight(module);
            patched.Add("ResolutionsExt.GetHeight");

            PatchSetQualitySaveSetValueQuality(module, refs);
            patched.Add("SetQualitySave/$setValueQuality$1861/$.MoveNext");

            PatchSetQualitySaveUpdateRecommended(module);
            patched.Add("SetQualitySave.updateRecommended");

            PatchSetQualitySaveLoad(module);
            patched.Add("SetQualitySave.load");
        }

        return patched;
    }

    // =========================================================================
    // Group A: Combat, Units, Pooling, Auras, Towers & Bot Isolation
    // =========================================================================

    private static void PatchSpecialItemConfigGetUnit(ModuleDefinition module)
    {
        var type = FwwPatches.FindType(module, "SpecialItemConfig");
        var method = FwwPatches.FindMethod(type, "getUnit", p => p.Count == 0);
        var unitsField = FwwPatches.FindField(type, "units");
        var calcUnitField = FwwPatches.FindField(type, "calcUnit");

        // Vanilla bug: if (calcUnit >= units.Length) calcUnit = units.Length; return units[calcUnit]; -> IndexOutOfRangeException.
        var body = new MethodBody(method) { InitLocals = false };
        var il = body.GetILProcessor();
        var retNull = il.Create(OpCodes.Ldnull);
        var checkHigh = il.Create(OpCodes.Ldarg_0);
        var doReturn = il.Create(OpCodes.Ldarg_0);

        // if (units == null || units.Length == 0) return null;
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, unitsField));
        il.Append(il.Create(OpCodes.Brfalse_S, retNull));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, unitsField));
        il.Append(il.Create(OpCodes.Ldlen));
        il.Append(il.Create(OpCodes.Brfalse_S, retNull));

        // if (calcUnit < 0) calcUnit = 0;
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, calcUnitField));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Bge_S, checkHigh));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Stfld, calcUnitField));

        // if (calcUnit >= units.Length) calcUnit = units.Length - 1;
        il.Append(checkHigh);
        il.Append(il.Create(OpCodes.Ldfld, calcUnitField));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, unitsField));
        il.Append(il.Create(OpCodes.Ldlen));
        il.Append(il.Create(OpCodes.Conv_I4));
        il.Append(il.Create(OpCodes.Blt_S, doReturn));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, unitsField));
        il.Append(il.Create(OpCodes.Ldlen));
        il.Append(il.Create(OpCodes.Conv_I4));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Sub));
        il.Append(il.Create(OpCodes.Stfld, calcUnitField));

        // return units[calcUnit];
        il.Append(doReturn);
        il.Append(il.Create(OpCodes.Ldfld, unitsField));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, calcUnitField));
        il.Append(il.Create(OpCodes.Ldelem_Ref));
        il.Append(il.Create(OpCodes.Ret));

        il.Append(retNull);
        il.Append(il.Create(OpCodes.Ret));
        body.OptimizeMacros();
        method.Body = body;
    }

    private static void PatchUnitMainReset(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var umType = FwwPatches.FindType(module, "UnitMain");
        var ucType = FwwPatches.FindType(module, "UnitCommon");
        var method = FwwPatches.FindMethod(umType, "reset", p => p.Count == 7);

        var aurasField = FwwPatches.FindField(umType, "auras");
        var auraSpeedField = FwwPatches.FindField(umType, "auraSpeed");
        var auraDamageField = FwwPatches.FindField(umType, "auraDamage");
        var slowSpeedField = FwwPatches.FindField(umType, "slowSpeed");
        var slowValueField = FwwPatches.FindField(umType, "slowValue");
        var magicEffectField = FwwPatches.FindField(umType, "magicEffect");
        var lastHitOwnerField = FwwPatches.FindField(ucType, "lastHitOwner");
        var lastHitOwnerIdField = FwwPatches.FindField(ucType, "lastHitOwnerId");

        // List<MagicEffect>.Clear()
        var magicListType = (GenericInstanceType)magicEffectField.FieldType;
        var magicClear = module.ImportReference(new MethodReference("Clear", module.TypeSystem.Void, magicListType) { HasThis = true });

        FwwPatches.EditBody(method, (body, il) =>
        {
            body.InitLocals = true;
            var vEnum = new VariableDefinition(refs.IEnumeratorType);
            var vGo = new VariableDefinition(refs.GameObjectType);
            body.Variables.Add(vEnum);
            body.Variables.Add(vGo);

            var first = body.Instructions[0];
            var afterAuras = il.Create(OpCodes.Nop);
            var loopCond = il.Create(OpCodes.Ldloc, vEnum);
            var loopBody = il.Create(OpCodes.Ldloc, vEnum);
            var afterMagic = il.Create(OpCodes.Nop);

            // Destroy all pooled UnitAura child GameObjects and clear auras Hashtable (prevents Human -> Bot aura leak!)
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, aurasField));
            il.InsertBefore(first, il.Create(OpCodes.Brfalse, afterAuras));

            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, aurasField));
            il.InsertBefore(first, il.Create(OpCodes.Callvirt, refs.HashtableGetValues));
            il.InsertBefore(first, il.Create(OpCodes.Callvirt, refs.IEnumerableGetEnumerator));
            il.InsertBefore(first, il.Create(OpCodes.Stloc, vEnum));
            il.InsertBefore(first, il.Create(OpCodes.Br, loopCond));

            il.InsertBefore(first, loopBody);
            il.InsertBefore(first, il.Create(OpCodes.Callvirt, refs.IEnumeratorGetCurrent));
            il.InsertBefore(first, il.Create(OpCodes.Isinst, refs.GameObjectType));
            il.InsertBefore(first, il.Create(OpCodes.Stloc, vGo));
            il.InsertBefore(first, il.Create(OpCodes.Ldloc, vGo));
            il.InsertBefore(first, il.Create(OpCodes.Ldnull));
            il.InsertBefore(first, il.Create(OpCodes.Call, refs.UnityObjOpInequality));
            il.InsertBefore(first, il.Create(OpCodes.Brfalse, loopCond));
            il.InsertBefore(first, il.Create(OpCodes.Ldloc, vGo));
            il.InsertBefore(first, il.Create(OpCodes.Call, refs.UnityObjDestroy));

            il.InsertBefore(first, loopCond);
            il.InsertBefore(first, il.Create(OpCodes.Callvirt, refs.IEnumeratorMoveNext));
            il.InsertBefore(first, il.Create(OpCodes.Brtrue, loopBody));

            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, aurasField));
            il.InsertBefore(first, il.Create(OpCodes.Callvirt, refs.HashtableClear));

            il.InsertBefore(first, afterAuras);

            // if (magicEffect != null) magicEffect.Clear();
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, magicEffectField));
            il.InsertBefore(first, il.Create(OpCodes.Brfalse, afterMagic));
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, magicEffectField));
            il.InsertBefore(first, il.Create(OpCodes.Callvirt, magicClear));
            il.InsertBefore(first, afterMagic);

            // auraSpeed = 0f; auraDamage = 0f; slowSpeed = false; slowValue = 0f; lastHitOwner = null; lastHitOwnerId = 0;
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_R4, 0f));
            il.InsertBefore(first, il.Create(OpCodes.Stfld, auraSpeedField));

            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_R4, 0f));
            il.InsertBefore(first, il.Create(OpCodes.Stfld, auraDamageField));

            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(first, il.Create(OpCodes.Stfld, slowSpeedField));

            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_R4, 0f));
            il.InsertBefore(first, il.Create(OpCodes.Stfld, slowValueField));

            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldnull));
            il.InsertBefore(first, il.Create(OpCodes.Stfld, lastHitOwnerField));

            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(first, il.Create(OpCodes.Stfld, lastHitOwnerIdField));
        });
    }

    private static void PatchUnitMainGetDamage(ModuleDefinition module)
    {
        var umType = FwwPatches.FindType(module, "UnitMain");
        var method = FwwPatches.FindMethod(umType, "getDamage", p => p.Count == 0);
        var auraDamageField = FwwPatches.FindField(umType, "auraDamage");

        FwwPatches.EditBody(method, (body, il) =>
        {
            // 1. Remove vanilla Bot->Player1 skill borrow (`if (Players.isBot(playerId)) num2 = 1;`)
            RemoveIsBotAssignOne(body, il, "UnitMain.getDamage");

            // 2. Apply auraDamage before returning final float value: `if (auraDamage > 0f) value += auraDamage;`
            var ret = body.Instructions[body.Instructions.Count - 1];
            if (ret.OpCode != OpCodes.Ret)
            {
                throw new InvalidOperationException("UnitMain.getDamage: expected final ret");
            }

            var checkStart = il.Create(OpCodes.Ldarg_0);
            FwwPatches.RetargetBranches(body, ret, checkStart);

            il.InsertBefore(ret, checkStart);
            il.InsertBefore(ret, il.Create(OpCodes.Ldfld, auraDamageField));
            il.InsertBefore(ret, il.Create(OpCodes.Ldc_R4, 0f));
            il.InsertBefore(ret, il.Create(OpCodes.Ble_Un, ret));
            il.InsertBefore(ret, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(ret, il.Create(OpCodes.Ldfld, auraDamageField));
            il.InsertBefore(ret, il.Create(OpCodes.Add));
        });
    }

    private static void PatchUnitMainGetSpeedRemoveBotBorrow(ModuleDefinition module)
    {
        var method = FwwPatches.FindMethod(module, "UnitMain", "getSpeed", p => p.Count == 0);
        FwwPatches.EditBody(method, (body, il) => RemoveIsBotAssignOne(body, il, "UnitMain.getSpeed"));
    }

    private static void PatchUnitMainOnCreateRemoveBotBorrow(ModuleDefinition module)
    {
        var method = FwwPatches.FindMethod(module, "UnitMain", "onCreate", p => p.Count == 2);
        FwwPatches.EditBody(method, (body, il) => RemoveIsBotAssignOne(body, il, "UnitMain.onCreate"));
    }

    private static void PatchPlayerMainInitRemoveBotBorrow(ModuleDefinition module)
    {
        var method = FwwPatches.FindMethod(module, "PlayerMain", "init", p => p.Count == 0);
        FwwPatches.EditBody(method, (body, il) => RemoveIsBotAssignOne(body, il, "PlayerMain.init"));
    }

    private static void RemoveIsBotAssignOne(MethodBody body, ILProcessor il, string label)
    {
        // Matches Boo's `if (Players.isBot(playerId)) num = 1;`:
        //   ldarg.0; ldfld playerId; call Players::isBot(int32); [ldc.i4 1; bne.un next | brfalse next]; ldc.i4 1; stloc X
        var ins = body.Instructions;
        int idx = -1;
        int len = 0;
        for (int i = 0; i <= ins.Count - 7; i++)
        {
            if (FwwPatches.IsLdargThis(ins[i], body)
                && ins[i + 1].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 1].Operand).Name == "playerId"
                && ins[i + 2].OpCode == OpCodes.Call && ((MethodReference)ins[i + 2].Operand).Name == "isBot")
            {
                if (FwwPatches.IsIntConst(ins[i + 3], 1)
                    && ins[i + 4].OpCode == OpCodes.Bne_Un
                    && FwwPatches.IsIntConst(ins[i + 5], 1)
                    && ins[i + 6].OpCode == OpCodes.Stloc
                    && ins[i + 4].Operand == ins[i + 7])
                {
                    idx = i;
                    len = 7;
                    break;
                }
                if (ins[i + 3].OpCode == OpCodes.Brfalse
                    && FwwPatches.IsIntConst(ins[i + 4], 1)
                    && ins[i + 5].OpCode == OpCodes.Stloc
                    && ins[i + 3].Operand == ins[i + 6])
                {
                    idx = i;
                    len = 6;
                    break;
                }
            }
        }

        if (idx < 0)
        {
            throw new InvalidOperationException($"{label}: `if (Players.isBot(playerId)) num = 1` pattern not found");
        }

        var oldStart = ins[idx];
        var next = ins[idx + len];
        FwwPatches.RetargetBranches(body, oldStart, next);
        for (int k = 0; k < len; k++)
        {
            il.Remove(ins[idx]);
        }
    }

    private static void PatchUnitMainHitTrebuchetGuard(ModuleDefinition module)
    {
        var method = FwwPatches.FindMethod(module, "UnitMain", "hit", p => p.Count == 0);

        // Move `unitTrebuchet.hit()` inside `if (unitMover.targets.attackTarget != null)` by retargeting
        // the brfalse from `ldarg.0; ldfld unitTrebuchet; callvirt Trebuchet::hit()` to the instruction right after `hit()`.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            bool patched = false;
            for (int i = 0; i < ins.Count - 4; i++)
            {
                if (ins[i].OpCode == OpCodes.Callvirt
                    && ((MethodReference)ins[i].Operand).DeclaringType.Name == "Trebuchet"
                    && ((MethodReference)ins[i].Operand).Name == "reload"
                    && FwwPatches.IsLdargThis(ins[i + 1], body)
                    && ins[i + 2].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 2].Operand).Name == "unitTrebuchet"
                    && ins[i + 3].OpCode == OpCodes.Callvirt && ((MethodReference)ins[i + 3].Operand).Name == "hit")
                {
                    var oldHitStart = ins[i + 1];
                    var afterHit = ins[i + 4];
                    int retargeted = 0;
                    foreach (var br in ins)
                    {
                        if (br.OpCode == OpCodes.Brfalse && br.Operand == oldHitStart)
                        {
                            br.Operand = afterHit;
                            retargeted++;
                        }
                    }
                    if (retargeted != 1)
                    {
                        throw new InvalidOperationException($"UnitMain.hit: expected 1 brfalse to unitTrebuchet.hit(), found {retargeted}");
                    }
                    patched = true;
                    break;
                }
            }

            if (!patched)
            {
                throw new InvalidOperationException("UnitMain.hit: unitTrebuchet.reload() -> unitTrebuchet.hit() pattern not found");
            }
        });
    }

    private static void PatchUnitMainHealingRadius(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var umType = FwwPatches.FindType(module, "UnitMain");
        var uiType = FwwPatches.FindType(module, "UnitInstance");
        var method = FwwPatches.FindMethod(umType, "healingRadius", p => p.Count == 3);
        var getUnitMainField = FwwPatches.FindField(uiType, "getPlayerIdUnitMain");

        // Vanilla bug: dispatches healingPercRPC on `this` instead of `unitInstance.getPlayerIdUnitMain`!
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            var uiVar = body.Variables.FirstOrDefault(v => v.VariableType.Name == "UnitInstance")
                ?? throw new InvalidOperationException("UnitMain.healingRadius: UnitInstance local not found");

            // Find: ldarg.0; callvirt get_NSView; ldarg.0; isinst MonoBehaviour; ldarg.0; dup; ldvirtftn healingPercRPC
            int idx = -1;
            for (int i = 0; i <= ins.Count - 7; i++)
            {
                if (FwwPatches.IsLdargThis(ins[i], body)
                    && ins[i + 1].OpCode == OpCodes.Callvirt && ((MethodReference)ins[i + 1].Operand).Name == "get_NSView"
                    && FwwPatches.IsLdargThis(ins[i + 2], body)
                    && ins[i + 3].OpCode == OpCodes.Isinst
                    && FwwPatches.IsLdargThis(ins[i + 4], body)
                    && ins[i + 5].OpCode == OpCodes.Dup
                    && ins[i + 6].OpCode == OpCodes.Ldvirtftn && ((MethodReference)ins[i + 6].Operand).Name == "healingPercRPC")
                {
                    idx = i;
                    break;
                }
            }

            if (idx < 0)
            {
                throw new InvalidOperationException("UnitMain.healingRadius: NSView.RPC(this, healingPercRPC) pattern not found");
            }

            // Find loop-continue target from preceding bne.un
            var prevBne = ins[idx - 1];
            if (prevBne.OpCode != OpCodes.Bne_Un)
            {
                throw new InvalidOperationException($"UnitMain.healingRadius: expected bne.un before RPC dispatch, got {prevBne.OpCode}");
            }
            var loopNext = (Instruction)prevBne.Operand;

            var targetVar = new VariableDefinition(umType);
            body.Variables.Add(targetVar);

            var anchor = ins[idx];
            // UnitMain target = unitInstance.getPlayerIdUnitMain;
            // if (target == null) continue;
            il.InsertBefore(anchor, il.Create(OpCodes.Ldloc, uiVar));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, getUnitMainField));
            il.InsertBefore(anchor, il.Create(OpCodes.Stloc, targetVar));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldloc, targetVar));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldnull));
            il.InsertBefore(anchor, il.Create(OpCodes.Call, refs.UnityObjOpEquality));
            il.InsertBefore(anchor, il.Create(OpCodes.Brtrue, loopNext));

            // Replace the three `ldarg.0` receiver loads with `ldloc targetVar`
            anchor.OpCode = OpCodes.Ldloc;
            anchor.Operand = targetVar;

            var secondThis = anchor.Next!.Next!;
            secondThis.OpCode = OpCodes.Ldloc;
            secondThis.Operand = targetVar;

            var thirdThis = secondThis.Next!.Next!;
            thirdThis.OpCode = OpCodes.Ldloc;
            thirdThis.Operand = targetVar;
        });
    }

    private static void PatchUnitMainDestroyRpcWorkerVillageNull(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var umType = FwwPatches.FindType(module, "UnitMain");
        var method = FwwPatches.FindMethod(umType, "destroyRPC", p => p.Count == 1);
        var workerVillageField = FwwPatches.FindField(umType, "workerVillage");

        // Vanilla bug at tail of destroyRPC: `if (worker && workerVillage.playerId == playerId) workerVillage.updateWorkers();`
        // Guard `workerVillage != null` before reading `workerVillage.playerId`.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            int idx = -1;
            int readOff = 0;
            Instruction? skipTarget = null;
            for (int i = 0; i <= ins.Count - 7; i++)
            {
                if (FwwPatches.IsLdargThis(ins[i], body)
                    && ins[i + 1].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 1].Operand).Name == "worker")
                {
                    if (FwwPatches.IsIntConst(ins[i + 2], 1)
                        && ins[i + 3].OpCode == OpCodes.Bne_Un
                        && FwwPatches.IsLdargThis(ins[i + 4], body)
                        && ins[i + 5].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 5].Operand).Name == "workerVillage"
                        && ins[i + 6].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 6].Operand).Name == "playerId")
                    {
                        idx = i;
                        readOff = 4;
                        skipTarget = (Instruction)ins[i + 3].Operand;
                        break;
                    }
                }
            }

            if (idx < 0 || skipTarget == null)
            {
                throw new InvalidOperationException("UnitMain.destroyRPC: unguarded workerVillage.playerId pattern not found");
            }

            var readVillage = ins[idx + readOff];
            il.InsertBefore(readVillage, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(readVillage, il.Create(OpCodes.Ldfld, workerVillageField));
            il.InsertBefore(readVillage, il.Create(OpCodes.Ldnull));
            il.InsertBefore(readVillage, il.Create(OpCodes.Call, refs.UnityObjOpEquality));
            il.InsertBefore(readVillage, il.Create(OpCodes.Brtrue, skipTarget));
        });
    }

    private static void PatchUnitAuraUpdate(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var auraType = FwwPatches.FindType(module, "UnitAura");
        var umType = FwwPatches.FindType(module, "UnitMain");
        var moverType = FwwPatches.FindType(module, "UnitMover");
        var method = FwwPatches.FindMethod(auraType, "Update", p => p.Count == 0);

        var unitMainField = FwwPatches.FindField(auraType, "unitMain");
        var layerMaskField = FwwPatches.FindField(auraType, "layerMask");
        var unitMoverField = FwwPatches.FindField(umType, "unitMover");
        var unitLayerMaskField = FwwPatches.FindField(moverType, "unitLayerMask");

        // Vanilla bug: UnitMain.onCreate() calls setAura() BEFORE UnitMover.lastInit() sets unitLayerMask,
        // so freshly spawned Auras have layerMask == 0 and never buff allies!
        // Fix: before Physics.OverlapSphere, guard unitMain != null && unitMain.unitMover != null
        // and sync `this.layerMask = this.unitMain.unitMover.unitLayerMask;`.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            Instruction? overlapAnchor = null;
            for (int i = 0; i < ins.Count; i++)
            {
                if (ins[i].OpCode == OpCodes.Stfld && ((FieldReference)ins[i].Operand).Name == "checkAuraTime")
                {
                    overlapAnchor = ins[i].Next;
                    break;
                }
            }

            var ret = ins[ins.Count - 1];
            if (overlapAnchor == null || ret.OpCode != OpCodes.Ret)
            {
                throw new InvalidOperationException("UnitAura.Update: checkAuraTime store anchor not found");
            }

            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Ldfld, unitMainField));
            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Ldnull));
            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Call, refs.UnityObjOpEquality));
            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Brtrue, ret));

            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Ldfld, unitMainField));
            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Ldfld, unitMoverField));
            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Ldnull));
            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Call, refs.UnityObjOpEquality));
            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Brtrue, ret));

            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Ldfld, unitMainField));
            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Ldfld, unitMoverField));
            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Ldfld, unitLayerMaskField));
            il.InsertBefore(overlapAnchor, il.Create(OpCodes.Stfld, layerMaskField));
        });
    }

    private static void PatchUnitInstanceOnCreate(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var type = FwwPatches.FindType(module, "UnitInstance");
        var method = FwwPatches.FindMethod(type, "onCreate", p => p.Count == 1);
        var aurasField = FwwPatches.FindField(type, "auras");
        var aurasTimeField = FwwPatches.FindField(type, "aurasTime");
        var checkAuraTimeField = FwwPatches.FindField(type, "checkAuraTime");

        // Clear pooled aura state on respawn so Human auras never contaminate recycled Bot units.
        var body = new MethodBody(method) { InitLocals = false };
        var il = body.GetILProcessor();
        var afterAuras = il.Create(OpCodes.Ldarg_0);
        var afterTime = il.Create(OpCodes.Ldarg_0);

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, aurasField));
        il.Append(il.Create(OpCodes.Brfalse_S, afterAuras));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, aurasField));
        il.Append(il.Create(OpCodes.Callvirt, refs.HashtableClear));

        il.Append(afterAuras);
        il.Append(il.Create(OpCodes.Ldfld, aurasTimeField));
        il.Append(il.Create(OpCodes.Brfalse_S, afterTime));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, aurasTimeField));
        il.Append(il.Create(OpCodes.Callvirt, refs.HashtableClear));

        il.Append(afterTime);
        il.Append(il.Create(OpCodes.Ldc_R4, 0f));
        il.Append(il.Create(OpCodes.Stfld, checkAuraTimeField));
        il.Append(il.Create(OpCodes.Ret));
        method.Body = body;
    }

    private static void PatchUnitInstanceUpdateAura(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var type = FwwPatches.FindType(module, "UnitInstance");
        var method = FwwPatches.FindMethod(type, "updateAura", p => p.Count == 2);
        var aurasField = FwwPatches.FindField(type, "auras");
        var aurasTimeField = FwwPatches.FindField(type, "aurasTime");

        // Vanilla bug: only adds when !ContainsKey(type), never refreshes aurasTime[type] = Time.time!
        // Fix: always set auras[type] = value; aurasTime[type] = Time.time; (Hashtable.set_Item handles both add and update).
        var body = new MethodBody(method) { InitLocals = false };
        var il = body.GetILProcessor();
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, aurasField));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldarg_2));
        il.Append(il.Create(OpCodes.Box, module.TypeSystem.Single));
        il.Append(il.Create(OpCodes.Callvirt, refs.HashtableSetItem));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, aurasTimeField));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Call, refs.TimeGetTime));
        il.Append(il.Create(OpCodes.Box, module.TypeSystem.Single));
        il.Append(il.Create(OpCodes.Callvirt, refs.HashtableSetItem));
        il.Append(il.Create(OpCodes.Ret));
        method.Body = body;
    }

    private static void PatchUnitInstanceUpdateTtl(ModuleDefinition module)
    {
        var method = FwwPatches.FindMethod(module, "UnitInstance", "Update", p => p.Count == 0);

        // UnitAura ticks every 2.0s; vanilla checks `result + 1f >= Time.time` so auras expire mid-interval!
        // Change TTL `1f` -> `2.5f` so auras remain active smoothly while in range.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            bool patched = false;
            for (int i = 1; i < ins.Count - 2; i++)
            {
                if (ins[i].OpCode == OpCodes.Ldc_R4 && ins[i].Operand is float f && Math.Abs(f - 1f) < 0.0001f
                    && ins[i + 1].OpCode == OpCodes.Add
                    && ins[i + 2].OpCode == OpCodes.Call && ((MethodReference)ins[i + 2].Operand).Name == "get_time")
                {
                    ins[i].Operand = 2.5f;
                    patched = true;
                    break;
                }
            }

            if (!patched)
            {
                throw new InvalidOperationException("UnitInstance.Update: `result + 1f >= Time.time` pattern not found");
            }
        });
    }

    private static void PatchTrebuchetBulletSlotSync(ModuleDefinition module, string methodName)
    {
        var type = FwwPatches.FindType(module, "Trebuchet");
        var method = FwwPatches.FindMethod(type, methodName, _ => true);

        // Vanilla bug: syncs `num = 1` (infinite default stones) and `num = 2`, never syncing paid slot 3 (`Trebuchet.bullets.3`)!
        // Fix: sync `num = 2` and `num = 3`.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            var stores = new List<Instruction>();
            for (int i = 1; i < ins.Count; i++)
            {
                if (ins[i].OpCode == OpCodes.Stloc
                    && ins[i].Operand is VariableDefinition vd
                    && vd.VariableType.Name == "Int32"
                    && (FwwPatches.IsIntConst(ins[i - 1], 1) || FwwPatches.IsIntConst(ins[i - 1], 2)))
                {
                    stores.Add(ins[i - 1]);
                }
            }

            if (stores.Count != 2
                || !FwwPatches.IsIntConst(stores[0], 1)
                || !FwwPatches.IsIntConst(stores[1], 2))
            {
                throw new InvalidOperationException($"Trebuchet.{methodName}: expected `num = 1` and `num = 2` stores, found {stores.Count}");
            }

            stores[0].OpCode = OpCodes.Ldc_I4;
            stores[0].Operand = 2;
            stores[1].OpCode = OpCodes.Ldc_I4;
            stores[1].Operand = 3;
        });
    }

    private static void PatchTrebuchetOnHit(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var type = FwwPatches.FindType(module, "Trebuchet");
        var method = FwwPatches.FindMethod(type, "OnHit", p => p.Count == 2);
        var effField = FwwPatches.FindField(type, "eff");
        var aimField = FwwPatches.FindField(type, "aim");

        // Vanilla bugs:
        // 1. Overlapping Slot 2 (10 shots) + Slot 1 reload (length 1) -> eff[index]/aim[index] IndexOutOfRangeException.
        // 2. `(eff[index].GetComponent(typeof(SFXEvent)) as SFXEvent).OnManual()` has no null check.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            var sfxTypeRef = ins
                .Where(i => i.OpCode == OpCodes.Callvirt && i.Operand is MethodReference mr && mr.Name == "OnManual")
                .Select(i => ((MethodReference)i.Operand).DeclaringType)
                .FirstOrDefault()
                ?? throw new InvalidOperationException("Trebuchet.OnHit: SFXEvent.OnManual declaring type not found");
            var sfxVar = new VariableDefinition(sfxTypeRef);
            body.Variables.Add(sfxVar);

            // Guard every `ldarg.0; ldfld eff|aim; ldarg.1; ldelem.ref; ldnull; call op_Inequality; brfalse skip`
            int guardedEffAim = 0;
            for (int i = 0; i <= ins.Count - 7; i++)
            {
                if (FwwPatches.IsLdargThis(ins[i], body)
                    && ins[i + 1].OpCode == OpCodes.Ldfld
                    && (((FieldReference)ins[i + 1].Operand).Name == "eff" || ((FieldReference)ins[i + 1].Operand).Name == "aim")
                    && ins[i + 2].OpCode == OpCodes.Ldarg && ReferenceEquals(ins[i + 2].Operand, method.Parameters[0])
                    && ins[i + 3].OpCode == OpCodes.Ldelem_Ref
                    && ins[i + 4].OpCode == OpCodes.Ldnull
                    && ins[i + 5].OpCode == OpCodes.Call && ((MethodReference)ins[i + 5].Operand).Name == "op_Inequality"
                    && ins[i + 6].OpCode == OpCodes.Brfalse)
                {
                    var field = ((FieldReference)ins[i + 1].Operand).Name == "eff" ? effField : aimField;
                    var skip = (Instruction)ins[i + 6].Operand;
                    var anchor = ins[i];
                    var guardStart = il.Create(OpCodes.Ldarg_0);
                    FwwPatches.RetargetBranches(body, anchor, guardStart);

                    // if (field == null || index < 0 || index >= field.Length) goto skip;
                    il.InsertBefore(anchor, guardStart);
                    il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, field));
                    il.InsertBefore(anchor, il.Create(OpCodes.Brfalse, skip));

                    il.InsertBefore(anchor, il.Create(OpCodes.Ldarg, method.Parameters[0]));
                    il.InsertBefore(anchor, il.Create(OpCodes.Ldc_I4_0));
                    il.InsertBefore(anchor, il.Create(OpCodes.Blt, skip));

                    il.InsertBefore(anchor, il.Create(OpCodes.Ldarg, method.Parameters[0]));
                    il.InsertBefore(anchor, il.Create(OpCodes.Ldarg_0));
                    il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, field));
                    il.InsertBefore(anchor, il.Create(OpCodes.Ldlen));
                    il.InsertBefore(anchor, il.Create(OpCodes.Conv_I4));
                    il.InsertBefore(anchor, il.Create(OpCodes.Bge, skip));

                    guardedEffAim++;
                    i += 15; // advance past newly inserted instructions
                }
            }

            if (guardedEffAim != 3)
            {
                throw new InvalidOperationException($"Trebuchet.OnHit: expected 3 eff/aim index checks, guarded {guardedEffAim}");
            }

            // Null-guard `SFXEvent.OnManual()`
            bool guardedSfx = false;
            for (int i = 0; i < ins.Count; i++)
            {
                if (ins[i].OpCode == OpCodes.Callvirt && ((MethodReference)ins[i].Operand).Name == "OnManual")
                {
                    var callOnManual = ins[i];
                    var afterCall = callOnManual.Next!;
                    il.InsertBefore(callOnManual, il.Create(OpCodes.Stloc, sfxVar));
                    il.InsertBefore(callOnManual, il.Create(OpCodes.Ldloc, sfxVar));
                    il.InsertBefore(callOnManual, il.Create(OpCodes.Ldnull));
                    il.InsertBefore(callOnManual, il.Create(OpCodes.Call, refs.UnityObjOpInequality));
                    il.InsertBefore(callOnManual, il.Create(OpCodes.Brfalse, afterCall));
                    il.InsertBefore(callOnManual, il.Create(OpCodes.Ldloc, sfxVar));
                    guardedSfx = true;
                    break;
                }
            }

            if (!guardedSfx)
            {
                throw new InvalidOperationException("Trebuchet.OnHit: SFXEvent.OnManual() call not found");
            }
        });
    }

    private static void PatchPlayerMainChooseTurret(ModuleDefinition module)
    {
        var pmType = FwwPatches.FindType(module, "PlayerMain");
        var genType = pmType.NestedTypes.Single(t => t.Name == "$_chooseTurret$1617");
        var enumType = genType.NestedTypes.Single(t => t.Name == "$");
        var method = FwwPatches.FindMethod(enumType, "MoveNext", p => p.Count == 0);

        // Vanilla bug: `hidingTurretWindow ? YieldDefault(3) : YieldDefault(2)` — inverted!
        // When hidingTurretWindow is false, loops forever in state 2 (no case 2!) locking chooseTurretProcessing = true.
        // Fix: invert branch (`brtrue` <-> `brfalse`) so true waits in state 2 and false finishes via state 3.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            bool patched = false;
            for (int i = 0; i < ins.Count - 1; i++)
            {
                if (ins[i].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i].Operand).Name == "hidingTurretWindow")
                {
                    if (ins[i + 1].OpCode == OpCodes.Brfalse)
                    {
                        ins[i + 1].OpCode = OpCodes.Brtrue;
                        patched = true;
                        break;
                    }
                    if (ins[i + 1].OpCode == OpCodes.Brtrue)
                    {
                        ins[i + 1].OpCode = OpCodes.Brfalse;
                        patched = true;
                        break;
                    }
                }
            }

            if (!patched)
            {
                throw new InvalidOperationException("PlayerMain/$_chooseTurret$1617/$.MoveNext: hidingTurretWindow branch not found");
            }
        });
    }

    private static void PatchPlayerMainHideTurretWindow(ModuleDefinition module)
    {
        var pmType = FwwPatches.FindType(module, "PlayerMain");
        var genType = pmType.NestedTypes.Single(t => t.Name == "$_hideTurretWindow$1637");
        var enumType = genType.NestedTypes.Single(t => t.Name == "$");
        var method = FwwPatches.FindMethod(enumType, "MoveNext", p => p.Count == 0);
        var selfField = FwwPatches.FindField(enumType, "$self_$1640");
        var turretCurrentInfoField = FwwPatches.FindField(pmType, "turretCurrentInfo");

        // Also clear `turretCurrentInfo = null;` right next to `turretCurrentObject = null;`.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var anchor = body.Instructions.FirstOrDefault(
                ins => ins.OpCode == OpCodes.Stfld && ((FieldReference)ins.Operand).Name == "turretCurrentObject")
                ?? throw new InvalidOperationException("PlayerMain/$_hideTurretWindow$1637: turretCurrentObject store not found");

            var after = anchor.Next!;
            il.InsertBefore(after, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(after, il.Create(OpCodes.Ldfld, selfField));
            il.InsertBefore(after, il.Create(OpCodes.Ldnull));
            il.InsertBefore(after, il.Create(OpCodes.Stfld, turretCurrentInfoField));
        });
    }

    private static void PatchPlayerMainUpgradeTowerNullGuard(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var pmType = FwwPatches.FindType(module, "PlayerMain");
        var genType = pmType.NestedTypes.Single(t => t.Name == "$upgradeTower$1653");
        var enumType = genType.NestedTypes.Single(t => t.Name == "$");
        var method = FwwPatches.FindMethod(enumType, "MoveNext", p => p.Count == 0);
        var selfField = FwwPatches.FindField(enumType, "$self_$1660");
        var turretCurrentInfoField = FwwPatches.FindField(pmType, "turretCurrentInfo");
        var placeField = FwwPatches.FindField(FwwPatches.FindType(module, "TurretInfo"), "place");
        var turretBuildingField = FwwPatches.FindField(FwwPatches.FindType(module, "BuildingPlace"), "turretBuilding");

        // Guard `turretCurrentInfo.place != null && turretCurrentInfo.place.turretBuilding != null`
        // before reading `turretCurrentInfo.place.turretBuilding.working`.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            int idx = -1;
            for (int i = 0; i <= ins.Count - 7; i++)
            {
                if (FwwPatches.IsLdargThis(ins[i], body)
                    && ins[i + 1].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 1].Operand).Name == "$self_$1660"
                    && ins[i + 2].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 2].Operand).Name == "turretCurrentInfo"
                    && ins[i + 3].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 3].Operand).Name == "place"
                    && ins[i + 4].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 4].Operand).Name == "turretBuilding"
                    && ins[i + 5].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 5].Operand).Name == "working"
                    && ins[i + 6].OpCode == OpCodes.Brtrue)
                {
                    idx = i;
                    break;
                }
            }

            if (idx < 0)
            {
                throw new InvalidOperationException("PlayerMain/$upgradeTower$1653: turretCurrentInfo.place.turretBuilding.working pattern not found");
            }

            var skipTarget = (Instruction)ins[idx + 6].Operand;
            var anchor = ins[idx];
            var guardStart = il.Create(OpCodes.Ldarg_0);
            FwwPatches.RetargetBranches(body, anchor, guardStart);

            // if (self.turretCurrentInfo.place == null) goto skipTarget;
            il.InsertBefore(anchor, guardStart);
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, selfField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, turretCurrentInfoField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, placeField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldnull));
            il.InsertBefore(anchor, il.Create(OpCodes.Call, refs.UnityObjOpEquality));
            il.InsertBefore(anchor, il.Create(OpCodes.Brtrue, skipTarget));

            // if (self.turretCurrentInfo.place.turretBuilding == null) goto skipTarget;
            il.InsertBefore(anchor, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, selfField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, turretCurrentInfoField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, placeField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, turretBuildingField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldnull));
            il.InsertBefore(anchor, il.Create(OpCodes.Call, refs.UnityObjOpEquality));
            il.InsertBefore(anchor, il.Create(OpCodes.Brtrue, skipTarget));
        });
    }

    private static void PatchPlayerMainBuildTurretRpcNullGuard(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var pmType = FwwPatches.FindType(module, "PlayerMain");
        var method = FwwPatches.FindMethod(pmType, "buildTurretRPC", p => p.Count == 5);
        var turretCurrentInfoField = FwwPatches.FindField(pmType, "turretCurrentInfo");
        var placeField = FwwPatches.FindField(FwwPatches.FindType(module, "TurretInfo"), "place");
        var turretBuildingField = FwwPatches.FindField(FwwPatches.FindType(module, "BuildingPlace"), "turretBuilding");

        // Vanilla bug: `if (turretCurrentInfo != null && turretCurrentInfo.place != null && turretCurrentInfo.place.turretBuilding.working) return;`
        // When place.turretBuilding is null, throws NullReferenceException!
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            int idx = -1;
            Instruction? proceedTarget = null;
            for (int i = 0; i <= ins.Count - 7; i++)
            {
                if (FwwPatches.IsLdargThis(ins[i], body)
                    && ins[i + 1].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 1].Operand).Name == "turretCurrentInfo"
                    && ins[i + 2].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 2].Operand).Name == "place"
                    && ins[i + 3].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 3].Operand).Name == "turretBuilding"
                    && ins[i + 4].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 4].Operand).Name == "working")
                {
                    if (FwwPatches.IsIntConst(ins[i + 5], 1) && ins[i + 6].OpCode == OpCodes.Bne_Un)
                    {
                        idx = i;
                        proceedTarget = (Instruction)ins[i + 6].Operand;
                        break;
                    }
                    if (ins[i + 5].OpCode == OpCodes.Brfalse)
                    {
                        idx = i;
                        proceedTarget = (Instruction)ins[i + 5].Operand;
                        break;
                    }
                }
            }

            if (idx < 0 || proceedTarget == null)
            {
                throw new InvalidOperationException("PlayerMain.buildTurretRPC: turretBuilding.working pattern not found");
            }

            var anchor = ins[idx];
            var guardStart = il.Create(OpCodes.Ldarg_0);
            FwwPatches.RetargetBranches(body, anchor, guardStart);

            // if (this.turretCurrentInfo.place.turretBuilding == null) goto proceedTarget;
            il.InsertBefore(anchor, guardStart);
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, turretCurrentInfoField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, placeField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, turretBuildingField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldnull));
            il.InsertBefore(anchor, il.Create(OpCodes.Call, refs.UnityObjOpEquality));
            il.InsertBefore(anchor, il.Create(OpCodes.Brtrue, proceedTarget));
        });
    }

    private static void PatchPlayerMainVillageBuildWindowUpdate(ModuleDefinition module)
    {
        var pmType = FwwPatches.FindType(module, "PlayerMain");
        var method = FwwPatches.FindMethod(pmType, "villageBuildWindowUpdate", p => p.Count == 0);
        var resourcesField = FwwPatches.FindField(pmType, "resources");

        // Vanilla bug: discounts player's wood balance via `Skills.getValue(playerId, "units.cost", resources)`
        // before comparing `value.wood >= gateButton.getCost()` (making village units appear unaffordable when you have the cost discount skill!).
        // Fix: load `this.resources` directly into `value`.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            int idx = -1;
            for (int i = 0; i <= ins.Count - 6; i++)
            {
                if (FwwPatches.IsLdargThis(ins[i], body)
                    && ins[i + 1].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 1].Operand).Name == "playerId"
                    && ins[i + 2].OpCode == OpCodes.Ldstr && (string)ins[i + 2].Operand == "units.cost"
                    && FwwPatches.IsLdargThis(ins[i + 3], body)
                    && ins[i + 4].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 4].Operand).Name == "resources"
                    && ins[i + 5].OpCode == OpCodes.Call && ((MethodReference)ins[i + 5].Operand).Name == "getValue")
                {
                    idx = i;
                    break;
                }
            }

            if (idx < 0)
            {
                throw new InvalidOperationException("PlayerMain.villageBuildWindowUpdate: Skills.getValue(playerId, \"units.cost\", resources) not found");
            }

            // Keep ins[idx+3] (`ldarg.0`) and ins[idx+4] (`ldfld resources`); remove [idx..idx+2] and [idx+5].
            var keepStart = ins[idx + 3];
            FwwPatches.RetargetBranches(body, ins[idx], keepStart);
            il.Remove(ins[idx + 5]);
            il.Remove(ins[idx + 2]);
            il.Remove(ins[idx + 1]);
            il.Remove(ins[idx]);
        });
    }

    private static void PatchPlayerMainTurretUpgradeWindowUpdate(ModuleDefinition module)
    {
        var method = FwwPatches.FindMethod(module, "PlayerMain", "turretUpgradeWindowUpdate", p => p.Count == 0);

        // Vanilla bug: `if (!flag) gateButton.lockBuild(); else gateButton.unlockBuild();` runs OUTSIDE `if (gateButton.index >= 0)`,
        // so max-level towers lock the Sell button (index == -1)!
        // Fix: retarget the `if (gateButton.index >= 0)` false branch (blt -> lockBuild check) directly to the loop MoveNext!
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            // Find `callvirt GateButton::unlockBuild()` followed by loop MoveNext anchor
            Instruction? lockCheckStart = null;
            Instruction? loopNext = null;
            for (int i = 0; i < ins.Count - 6; i++)
            {
                if (ins[i].OpCode == OpCodes.Ldloc
                    && ins[i + 1].OpCode == OpCodes.Brtrue
                    && ins[i + 2].OpCode == OpCodes.Ldloc
                    && ins[i + 3].OpCode == OpCodes.Callvirt && ((MethodReference)ins[i + 3].Operand).Name == "lockBuild"
                    && ins[i + 4].OpCode == OpCodes.Br
                    && ins[i + 5].OpCode == OpCodes.Ldloc
                    && ins[i + 6].OpCode == OpCodes.Callvirt && ((MethodReference)ins[i + 6].Operand).Name == "unlockBuild")
                {
                    lockCheckStart = ins[i];
                    loopNext = ins[i + 7];
                    break;
                }
            }

            if (lockCheckStart == null || loopNext == null)
            {
                throw new InvalidOperationException("PlayerMain.turretUpgradeWindowUpdate: lockBuild/unlockBuild block not found");
            }

            // Find the preceding `ldfld GateButton::index; ldc.i4 0; blt lockCheckStart`
            int retargeted = 0;
            for (int i = 2; i < ins.Count; i++)
            {
                if (ins[i].OpCode == OpCodes.Blt
                    && ins[i].Operand == lockCheckStart
                    && FwwPatches.IsIntConst(ins[i - 1], 0)
                    && ins[i - 2].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i - 2].Operand).Name == "index")
                {
                    ins[i].Operand = loopNext;
                    retargeted++;
                }
            }

            if (retargeted != 1)
            {
                throw new InvalidOperationException($"PlayerMain.turretUpgradeWindowUpdate: expected 1 index<0 blt to lockBuild, found {retargeted}");
            }
        });
    }

    private static void PatchBulletResetCancelInvoke(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var method = FwwPatches.FindMethod(module, "Bullet", "Reset", p => p.Count == 1);

        // Call CancelInvoke() right alongside StopAllCoroutines() so recycled bullets never self-destruct early from a prior destroyYield timer.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var first = body.Instructions[0];
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Call, refs.MonoCancelInvoke));
        });
    }

    private static void PatchBulletHitObjectBranchLevel(ModuleDefinition module)
    {
        var bulletType = FwwPatches.FindType(module, "Bullet");
        var method = FwwPatches.FindMethod(bulletType, "hitObject", p => p.Count == 2);
        var branchLevelField = FwwPatches.FindField(bulletType, "branchLevel");

        // Vanilla bug: `unitInstance.getPlayerIdUnitMain.hit(hitOwner, null, damage, spec, specValue);`
        // Passing `null` defeats Block special against all ranged/tower/trebuchet attacks!
        // Fix: pass `this.branchLevel` instead of `null`.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            bool patched = false;
            for (int i = 0; i <= ins.Count - 8; i++)
            {
                if (ins[i].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i].Operand).Name == "getPlayerIdUnitMain"
                    && FwwPatches.IsLdargThis(ins[i + 1], body)
                    && ins[i + 2].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 2].Operand).Name == "hitOwner"
                    && ins[i + 3].OpCode == OpCodes.Ldnull
                    && FwwPatches.IsLdargThis(ins[i + 4], body)
                    && ins[i + 5].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 5].Operand).Name == "damage")
                {
                    var nullIns = ins[i + 3];
                    il.InsertBefore(nullIns, il.Create(OpCodes.Ldarg_0));
                    nullIns.OpCode = OpCodes.Ldfld;
                    nullIns.Operand = branchLevelField;
                    patched = true;
                    break;
                }
            }

            if (!patched)
            {
                throw new InvalidOperationException("Bullet.hitObject: getPlayerIdUnitMain.hit(hitOwner, null, damage, ...) not found");
            }
        });
    }

    private static void PatchVillageMainUpgradeVillageRpc(ModuleDefinition module)
    {
        var vmType = FwwPatches.FindType(module, "VillageMain");
        var vwType = FwwPatches.FindType(module, "VillageWorker");
        var method = FwwPatches.FindMethod(vmType, "upgradeVillageRPC", p => p.Count == 0);

        var levelField = FwwPatches.FindField(vmType, "level");
        var typeField = FwwPatches.FindField(vmType, "type");
        var workersCountField = FwwPatches.FindField(vmType, "workersCount");
        var workersField = FwwPatches.FindField(vmType, "workers");
        var unitMainField = FwwPatches.FindField(vwType, "unitMain");
        var vwCtor = FwwPatches.FindMethod(vwType, ".ctor", p => p.Count == 0);
        var updateTimeToCatch = FwwPatches.FindMethod(vmType, "updateTimeToCatch", p => p.Count == 0);
        var getUpgradeValue = FwwPatches.FindMethod(vmType, "getUpgradeValue", p => p.Count == 2);
        var updateWorkers = FwwPatches.FindMethod(vmType, "updateWorkers", p => p.Count == 0);
        var updateVillageInfo = FwwPatches.FindMethod(vmType, "updateVillageInfo", p => p.Count == 0);

        // Vanilla bugs:
        // 1. workers.Clone() throws NRE if workers == null.
        // 2. Loop indexes array[num] instead of array[i].
        // 3. Only initializes ONE new VillageWorker (`if (workers.Length > num)`) leaving remaining slots null!
        var body = new MethodBody(method) { InitLocals = true };
        var vOld = new VariableDefinition(new ArrayType(vwType));
        var vNum = new VariableDefinition(module.TypeSystem.Int32);
        var vI = new VariableDefinition(module.TypeSystem.Int32);
        body.Variables.Add(vOld);
        body.Variables.Add(vNum);
        body.Variables.Add(vI);

        var il = body.GetILProcessor();
        var notCastle = il.Create(OpCodes.Ldarg_0);
        var afterCount = il.Create(OpCodes.Ldarg_0);
        var fillLoopCond = il.Create(OpCodes.Ldloc, vNum);
        var fillLoopBody = il.Create(OpCodes.Ldarg_0);
        var copyLoopCond = il.Create(OpCodes.Ldloc, vI);
        var copyLoopBody = il.Create(OpCodes.Ldloc, vOld);
        var copyLoopNext = il.Create(OpCodes.Ldloc, vI);
        var afterCopy = il.Create(OpCodes.Br, fillLoopCond);
        var finish = il.Create(OpCodes.Ldarg_0);

        // level++; updateTimeToCatch();
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, levelField));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Add));
        il.Append(il.Create(OpCodes.Stfld, levelField));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Call, updateTimeToCatch));

        // if (type == VillageType.Castle (1)) workersCount = 5; else workersCount = getUpgradeValue(level, workersCount);
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, typeField));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Bne_Un, notCastle));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_5));
        il.Append(il.Create(OpCodes.Stfld, workersCountField));
        il.Append(il.Create(OpCodes.Br, afterCount));

        il.Append(notCastle);
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, levelField));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, workersCountField));
        il.Append(il.Create(OpCodes.Callvirt, getUpgradeValue));
        il.Append(il.Create(OpCodes.Stfld, workersCountField));

        // VillageWorker[] old = workers; workers = new VillageWorker[workersCount]; num = 0;
        il.Append(afterCount);
        il.Append(il.Create(OpCodes.Ldfld, workersField));
        il.Append(il.Create(OpCodes.Stloc, vOld));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, workersCountField));
        il.Append(il.Create(OpCodes.Newarr, vwType));
        il.Append(il.Create(OpCodes.Stfld, workersField));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Stloc, vNum));

        // if (old != null) { for (i = 0; i < old.Length; i++) { if (old[i] != null && num < workers.Length) { workers[num] = old[i]; workers[num].unitMain = old[i].unitMain; num++; } } }
        il.Append(il.Create(OpCodes.Ldloc, vOld));
        il.Append(il.Create(OpCodes.Brfalse, afterCopy));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Stloc, vI));
        il.Append(il.Create(OpCodes.Br, copyLoopCond));

        il.Append(copyLoopBody);
        il.Append(il.Create(OpCodes.Ldloc, vI));
        il.Append(il.Create(OpCodes.Ldelem_Ref));
        il.Append(il.Create(OpCodes.Brfalse, copyLoopNext));

        il.Append(il.Create(OpCodes.Ldloc, vNum));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, workersField));
        il.Append(il.Create(OpCodes.Ldlen));
        il.Append(il.Create(OpCodes.Conv_I4));
        il.Append(il.Create(OpCodes.Bge, copyLoopNext));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, workersField));
        il.Append(il.Create(OpCodes.Ldloc, vNum));
        il.Append(il.Create(OpCodes.Ldloc, vOld));
        il.Append(il.Create(OpCodes.Ldloc, vI));
        il.Append(il.Create(OpCodes.Ldelem_Ref));
        il.Append(il.Create(OpCodes.Stelem_Ref));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, workersField));
        il.Append(il.Create(OpCodes.Ldloc, vNum));
        il.Append(il.Create(OpCodes.Ldelem_Ref));
        il.Append(il.Create(OpCodes.Ldloc, vOld));
        il.Append(il.Create(OpCodes.Ldloc, vI));
        il.Append(il.Create(OpCodes.Ldelem_Ref));
        il.Append(il.Create(OpCodes.Ldfld, unitMainField));
        il.Append(il.Create(OpCodes.Stfld, unitMainField));

        il.Append(il.Create(OpCodes.Ldloc, vNum));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Add));
        il.Append(il.Create(OpCodes.Stloc, vNum));

        il.Append(copyLoopNext);
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Add));
        il.Append(il.Create(OpCodes.Stloc, vI));

        il.Append(copyLoopCond);
        il.Append(il.Create(OpCodes.Ldloc, vOld));
        il.Append(il.Create(OpCodes.Ldlen));
        il.Append(il.Create(OpCodes.Conv_I4));
        il.Append(il.Create(OpCodes.Blt, copyLoopBody));

        // while (num < workers.Length) { workers[num] = new VillageWorker(); num++; }
        il.Append(afterCopy);

        il.Append(fillLoopBody);
        il.Append(il.Create(OpCodes.Ldfld, workersField));
        il.Append(il.Create(OpCodes.Ldloc, vNum));
        il.Append(il.Create(OpCodes.Newobj, vwCtor));
        il.Append(il.Create(OpCodes.Stelem_Ref));
        il.Append(il.Create(OpCodes.Ldloc, vNum));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Add));
        il.Append(il.Create(OpCodes.Stloc, vNum));

        il.Append(fillLoopCond);
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, workersField));
        il.Append(il.Create(OpCodes.Ldlen));
        il.Append(il.Create(OpCodes.Conv_I4));
        il.Append(il.Create(OpCodes.Blt, fillLoopBody));

        // updateWorkers(); updateVillageInfo();
        il.Append(finish);
        il.Append(il.Create(OpCodes.Callvirt, updateWorkers));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Callvirt, updateVillageInfo));
        il.Append(il.Create(OpCodes.Ret));
        body.OptimizeMacros();
        method.Body = body;
    }

    private static void PatchGlobalEventsOnUnitDie(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var geType = FwwPatches.FindType(module, "GlobalEvents");
        var method = FwwPatches.FindMethod(geType, "OnUnitDie", p => p.Count == 3);
        var umType = FwwPatches.FindType(module, "UnitMain");
        var buType = FwwPatches.FindType(module, "BuildingUnit");
        var itemType = FwwPatches.FindType(module, "UnitDataBranchItem");
        var statAdd = FwwPatches.FindMethod(module, "Statistic", "addValue", p => p.Count == 3 && p[2].ParameterType.Name == "Int32");
        var getUnitItemData = FwwPatches.FindMethod(module, "GlobalUnitList", "getUnitItemData", p => p.Count == 2 && p[0].ParameterType.Name == "Int32");
        var onUnitDestroy = FwwPatches.FindMethod(module, "GlobalUnitList", "onUnitDestroy", p => p.Count == 2);
        var isBot = FwwPatches.FindMethod(module, "Players", "isBot", p => p.Count == 1);
        var achPlayerId = FwwPatches.FindField(FwwPatches.FindType(module, "Achievements"), "playerId");
        var achOnUnitDie = FwwPatches.FindMethod(module, "AchievementsConfigEvents", "OnUnitDie", p => p.Count == 1);
        var unitField = FwwPatches.FindField(umType, "unit");
        var branchField = FwwPatches.FindField(buType, "branch");
        var levelField = FwwPatches.FindField(buType, "level");

        // Null-guard `unitCommon as UnitMain`, `um.unit`, and `unitItemData` so death never throws NRE inside destroyRPC.
        var body = new MethodBody(method) { InitLocals = true };
        var vUm = new VariableDefinition(umType);
        var vItem = new VariableDefinition(itemType);
        body.Variables.Add(vUm);
        body.Variables.Add(vItem);

        var il = body.GetILProcessor();
        var afterDestroy = il.Create(OpCodes.Ldarg_1);
        var fireEvent = il.Create(OpCodes.Ldarg_0);

        // Statistic.addValue(killerId, "unitsKilled", 1);
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldstr, "unitsKilled"));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Call, statAdd));

        // UnitMain um = unitCommon as UnitMain; if (um != null && um.unit != null) { ... }
        il.Append(il.Create(OpCodes.Ldarg_2));
        il.Append(il.Create(OpCodes.Isinst, umType));
        il.Append(il.Create(OpCodes.Stloc, vUm));
        il.Append(il.Create(OpCodes.Ldloc, vUm));
        il.Append(il.Create(OpCodes.Ldnull));
        il.Append(il.Create(OpCodes.Call, refs.UnityObjOpInequality));
        il.Append(il.Create(OpCodes.Brfalse, fireEvent));
        il.Append(il.Create(OpCodes.Ldloc, vUm));
        il.Append(il.Create(OpCodes.Ldfld, unitField));
        il.Append(il.Create(OpCodes.Brfalse, fireEvent));

        // UnitDataBranchItem item = GlobalUnitList.getUnitItemData(um.unit.branch, um.unit.level);
        // if (item != null) GlobalUnitList.onUnitDestroy(item, unitOwnerId);
        il.Append(il.Create(OpCodes.Ldloc, vUm));
        il.Append(il.Create(OpCodes.Ldfld, unitField));
        il.Append(il.Create(OpCodes.Ldfld, branchField));
        il.Append(il.Create(OpCodes.Ldloc, vUm));
        il.Append(il.Create(OpCodes.Ldfld, unitField));
        il.Append(il.Create(OpCodes.Ldfld, levelField));
        il.Append(il.Create(OpCodes.Call, getUnitItemData));
        il.Append(il.Create(OpCodes.Stloc, vItem));
        il.Append(il.Create(OpCodes.Ldloc, vItem));
        il.Append(il.Create(OpCodes.Ldnull));
        il.Append(il.Create(OpCodes.Call, refs.UnityObjOpInequality));
        il.Append(il.Create(OpCodes.Brfalse, afterDestroy));
        il.Append(il.Create(OpCodes.Ldloc, vItem));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Call, onUnitDestroy));

        // if (!Players.isBot(killerId) && killerId > 0) { Achievements.playerId = killerId; AchievementsConfigEvents.OnUnitDie(um.unit); }
        il.Append(afterDestroy);
        il.Append(il.Create(OpCodes.Call, isBot));
        il.Append(il.Create(OpCodes.Brtrue, fireEvent));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Ble, fireEvent));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Stsfld, achPlayerId));
        il.Append(il.Create(OpCodes.Ldloc, vUm));
        il.Append(il.Create(OpCodes.Ldfld, unitField));
        il.Append(il.Create(OpCodes.Call, achOnUnitDie));

        // GlobalEventsExt.OnUnitDieEvent(unitOwnerId, killerId, unitCommon);
        il.Append(fireEvent);
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldarg_2));
        il.Append(il.Create(OpCodes.Call, refs.GlobalEventsExtOnUnitDieEvent));
        il.Append(il.Create(OpCodes.Ret));
        body.OptimizeMacros();
        method.Body = body;
    }

    private static void PatchUnitDataBranchItemAddUnit(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var itemType = FwwPatches.FindType(module, "UnitDataBranchItem");
        var branchType = FwwPatches.FindType(module, "UnitDataBranch");
        var method = FwwPatches.FindMethod(itemType, "addUnit", p => p.Count == 1);
        var topField = FwwPatches.FindField(itemType, "unitDataBranchTop");
        var countField = FwwPatches.FindField(branchType, "unitCount");

        var body = new MethodBody(method) { InitLocals = false };
        var il = body.GetILProcessor();
        var ret = il.Create(OpCodes.Ret);

        EmitUnitCountBoundsCheck(il, ret, topField, countField, refs);
        // unitDataBranchTop.unitCount[playerId - 1]++;
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, topField));
        il.Append(il.Create(OpCodes.Ldfld, countField));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Sub));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, topField));
        il.Append(il.Create(OpCodes.Ldfld, countField));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Sub));
        il.Append(il.Create(OpCodes.Ldelem_I4));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Add));
        il.Append(il.Create(OpCodes.Stelem_I4));
        il.Append(ret);
        body.OptimizeMacros();
        method.Body = body;
    }

    private static void PatchUnitDataBranchItemDeleteUnit(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var itemType = FwwPatches.FindType(module, "UnitDataBranchItem");
        var branchType = FwwPatches.FindType(module, "UnitDataBranch");
        var method = FwwPatches.FindMethod(itemType, "deleteUnit", p => p.Count == 1);
        var topField = FwwPatches.FindField(itemType, "unitDataBranchTop");
        var countField = FwwPatches.FindField(branchType, "unitCount");

        var body = new MethodBody(method) { InitLocals = false };
        var il = body.GetILProcessor();
        var ret = il.Create(OpCodes.Ret);

        EmitUnitCountBoundsCheck(il, ret, topField, countField, refs);
        // unitDataBranchTop.unitCount[playerId - 1]--;
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, topField));
        il.Append(il.Create(OpCodes.Ldfld, countField));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Sub));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, topField));
        il.Append(il.Create(OpCodes.Ldfld, countField));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Sub));
        il.Append(il.Create(OpCodes.Ldelem_I4));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Sub));
        il.Append(il.Create(OpCodes.Stelem_I4));

        // if (unitDataBranchTop.unitCount[playerId - 1] < 0) unitDataBranchTop.unitCount[playerId - 1] = 0;
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, topField));
        il.Append(il.Create(OpCodes.Ldfld, countField));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Sub));
        il.Append(il.Create(OpCodes.Ldelem_I4));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Bge, ret));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, topField));
        il.Append(il.Create(OpCodes.Ldfld, countField));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Sub));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Stelem_I4));
        il.Append(ret);
        body.OptimizeMacros();
        method.Body = body;
    }

    private static void PatchUnitDataBranchItemGetUnitCount(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var itemType = FwwPatches.FindType(module, "UnitDataBranchItem");
        var branchType = FwwPatches.FindType(module, "UnitDataBranch");
        var method = FwwPatches.FindMethod(itemType, "getUnitCount", p => p.Count == 1);
        var topField = FwwPatches.FindField(itemType, "unitDataBranchTop");
        var countField = FwwPatches.FindField(branchType, "unitCount");

        var body = new MethodBody(method) { InitLocals = false };
        var il = body.GetILProcessor();
        var retZero = il.Create(OpCodes.Ldc_I4_0);

        EmitUnitCountBoundsCheck(il, retZero, topField, countField, refs);
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, topField));
        il.Append(il.Create(OpCodes.Ldfld, countField));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Sub));
        il.Append(il.Create(OpCodes.Ldelem_I4));
        il.Append(il.Create(OpCodes.Ret));

        il.Append(retZero);
        il.Append(il.Create(OpCodes.Ret));
        body.OptimizeMacros();
        method.Body = body;
    }

    private static void EmitUnitCountBoundsCheck(
        ILProcessor il,
        Instruction failTarget,
        FieldDefinition topField,
        FieldDefinition countField,
        UnityScriptBugRefs refs)
    {
        // if (playerId <= 0 || unitDataBranchTop == null || unitDataBranchTop.unitCount == null || playerId - 1 >= unitDataBranchTop.unitCount.Length) goto failTarget;
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Ble, failTarget));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, topField));
        il.Append(il.Create(OpCodes.Ldnull));
        il.Append(il.Create(OpCodes.Call, refs.UnityObjOpEquality));
        il.Append(il.Create(OpCodes.Brtrue, failTarget));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, topField));
        il.Append(il.Create(OpCodes.Ldfld, countField));
        il.Append(il.Create(OpCodes.Brfalse, failTarget));

        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Sub));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, topField));
        il.Append(il.Create(OpCodes.Ldfld, countField));
        il.Append(il.Create(OpCodes.Ldlen));
        il.Append(il.Create(OpCodes.Conv_I4));
        il.Append(il.Create(OpCodes.Bge, failTarget));
    }

    // =========================================================================
    // Group B: Menu, Upgrades, Save Slots, Dead Servers & UI Safety
    // =========================================================================

    private static void PatchLocalizationChangeChooseLanguage(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var locType = FwwPatches.FindType(module, "LocalizationChange");
        var genType = locType.NestedTypes.Single(t => t.Name == "$ChooseLanguage$2094");
        var enumType = genType.NestedTypes.Single(t => t.Name == "$");
        var method = FwwPatches.FindMethod(enumType, "MoveNext", p => p.Count == 0);
        var selfField = FwwPatches.FindField(enumType, "$self_$2096");
        var alwaysEnabledField = FwwPatches.FindField(locType, "alwaysEnabled");

        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;

            // 1. Fix typo "LastLanguagePrefix" -> "LastLanguagePostfix" + call PlayerPrefs.Save() right after SetString
            bool fixedKey = false;
            for (int i = 0; i < ins.Count - 4; i++)
            {
                if (ins[i].OpCode == OpCodes.Ldstr && (string)ins[i].Operand == "LastLanguagePrefix"
                    && ins[i + 4].OpCode == OpCodes.Call && ((MethodReference)ins[i + 4].Operand).Name == "SetString")
                {
                    ins[i].Operand = "LastLanguagePostfix";
                    il.InsertAfter(ins[i + 4], il.Create(OpCodes.Call, refs.PlayerPrefsSave));
                    fixedKey = true;
                    break;
                }
            }
            if (!fixedKey)
            {
                throw new InvalidOperationException("LocalizationChange.$ChooseLanguage: 'LastLanguagePrefix' not found");
            }

            // 2. Guard `MainLoader.restartGame()` with `!App.inGame && !self.alwaysEnabled`
            //    so first-run language picker (alwaysEnabled == true) doesn't double-fire boot!
            bool guardedRestart = false;
            for (int i = 2; i < ins.Count; i++)
            {
                if (ins[i].OpCode == OpCodes.Call && ((MethodReference)ins[i].Operand).Name == "restartGame"
                    && ins[i - 1].OpCode == OpCodes.Brtrue
                    && ins[i - 2].OpCode == OpCodes.Ldsfld && ((FieldReference)ins[i - 2].Operand).Name == "inGame")
                {
                    var skipTarget = (Instruction)ins[i - 1].Operand;
                    var callRestart = ins[i];
                    il.InsertBefore(callRestart, il.Create(OpCodes.Ldarg_0));
                    il.InsertBefore(callRestart, il.Create(OpCodes.Ldfld, selfField));
                    il.InsertBefore(callRestart, il.Create(OpCodes.Ldfld, alwaysEnabledField));
                    il.InsertBefore(callRestart, il.Create(OpCodes.Brtrue, skipTarget));
                    guardedRestart = true;
                    break;
                }
            }
            if (!guardedRestart)
            {
                throw new InvalidOperationException("LocalizationChange.$ChooseLanguage: MainLoader.restartGame() not found");
            }
        });
    }

    private static void PatchInGameSubmenuShowHide(ModuleDefinition module, UnityScriptBugRefs refs, string methodName)
    {
        var type = FwwPatches.FindType(module, "InGameSubmenu");
        var method = FwwPatches.FindMethod(type, methodName, p => p.Count == 0);
        var shownField = FwwPatches.FindField(type, "shown");
        var completedField = FwwPatches.FindField(type, "completed");
        var playPauseField = FwwPatches.FindField(type, "playPause");
        var applyMethod = FwwPatches.FindMethod(type, "apply", p => p.Count == 0);

        var appType = FwwPatches.FindType(module, "App");
        var mainCamField = FwwPatches.FindField(appType, "mainCameraMovement");
        var camMoveType = FwwPatches.FindType(module, "CameraMovement");
        var endedViewField = FwwPatches.FindField(camMoveType, "endedView");
        var viewMethod = FwwPatches.FindMethod(appType, methodName == "show" ? "gameMenuView" : "restoreViewAuto", p => p.Count == 0);

        // Check `completed && App.mainCameraMovement != null && App.mainCameraMovement.endedView`
        // BEFORE mutating `shown` or `completed` (prevents permanent pause soft-lock on Back during intro pan!).
        bool isShow = methodName == "show";
        var body = new MethodBody(method) { InitLocals = false };
        var il = body.GetILProcessor();
        var ret = il.Create(OpCodes.Ret);
        var startApply = il.Create(OpCodes.Ldarg_0);

        // show: if (shown) return;   hide: if (!shown) return;
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, shownField));
        il.Append(il.Create(isShow ? OpCodes.Brtrue : OpCodes.Brfalse, ret));

        // if (!completed) return;
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, completedField));
        il.Append(il.Create(OpCodes.Brfalse, ret));

        // if (App.mainCameraMovement == null || !App.mainCameraMovement.endedView) return;
        il.Append(il.Create(OpCodes.Ldsfld, mainCamField));
        il.Append(il.Create(OpCodes.Ldnull));
        il.Append(il.Create(OpCodes.Call, refs.UnityObjOpEquality));
        il.Append(il.Create(OpCodes.Brtrue, ret));

        il.Append(il.Create(OpCodes.Ldsfld, mainCamField));
        il.Append(il.Create(OpCodes.Ldfld, endedViewField));
        il.Append(il.Create(OpCodes.Brfalse, ret));

        // shown = isShow; completed = false;
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(isShow ? OpCodes.Ldc_I4_1 : OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Stfld, shownField));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Stfld, completedField));

        // if (playPause) App.gameMenuView() / App.restoreViewAuto();
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, playPauseField));
        il.Append(il.Create(OpCodes.Brfalse, startApply));
        il.Append(il.Create(OpCodes.Call, viewMethod));

        // StartCoroutine_Auto(apply());
        il.Append(startApply);
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Call, applyMethod));
        il.Append(il.Create(OpCodes.Call, refs.MonoStartCoroutineAuto));
        il.Append(il.Create(OpCodes.Pop));
        il.Append(ret);
        body.OptimizeMacros();
        method.Body = body;
    }

    private static void PatchInGameSubmenuUpdate(ModuleDefinition module)
    {
        var type = FwwPatches.FindType(module, "InGameSubmenu");
        var method = FwwPatches.FindMethod(type, "Update", p => p.Count == 0);
        var playPauseField = FwwPatches.FindField(type, "playPause");

        // Only the pause menu instance (`playPause == true`) should handle Escape/Back key.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var first = body.Instructions[0];
            var ret = body.Instructions[body.Instructions.Count - 1];
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, playPauseField));
            il.InsertBefore(first, il.Create(OpCodes.Brfalse, ret));
        });
    }

    private static void PatchServerShortCircuit(ModuleDefinition module)
    {
        var serverType = FwwPatches.FindType(module, "Server");
        var cfgGen = serverType.NestedTypes.Single(t => t.Name == "$checkConfig$1814");
        var cfgEnum = cfgGen.NestedTypes.Single(t => t.Name == "$");
        var cfgMoveNext = FwwPatches.FindMethod(cfgEnum, "MoveNext", p => p.Count == 0);

        // Short-circuit checkConfig coroutine to return false immediately (stops dead file://config.unity3d & http://firstwoodwar.com WWW).
        var boolBody = new MethodBody(cfgMoveNext) { InitLocals = false };
        var bil = boolBody.GetILProcessor();
        bil.Append(bil.Create(OpCodes.Ldc_I4_0));
        bil.Append(bil.Create(OpCodes.Ret));
        cfgMoveNext.Body = boolBody;

        foreach (var name in new[] { "checkOffers", "checkBullets", "checkSales", "checkTime" })
        {
            var m = FwwPatches.FindMethod(serverType, name, p => p.Count == 0);
            var vb = new MethodBody(m) { InitLocals = false };
            vb.GetILProcessor().Append(vb.GetILProcessor().Create(OpCodes.Ret));
            m.Body = vb;
        }
    }

    private static void PatchMainLoaderLoadMenu(ModuleDefinition module)
    {
        var mlType = FwwPatches.FindType(module, "MainLoader");
        var genType = mlType.NestedTypes.Single(t => t.Name == "$loadMenu$2223");
        var enumType = genType.NestedTypes.Single(t => t.Name == "$");
        var method = FwwPatches.FindMethod(enumType, "MoveNext", p => p.Count == 0);

        // Skip dead TapjoyPlugin.RequestTapjoyConnect (Android 12 restricted DeviceId) and 3s artificial WaitForSeconds(3f) stall.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            int idxTapjoyStart = -1;
            int idxCase5 = -1;
            for (int i = 0; i < ins.Count; i++)
            {
                if (idxTapjoyStart < 0 && ins[i].OpCode == OpCodes.Call && ((MethodReference)ins[i].Operand).Name == "get_tapJoyId")
                {
                    idxTapjoyStart = i;
                }
                if (idxTapjoyStart >= 0 && ins[i].OpCode == OpCodes.Call && ((MethodReference)ins[i].Operand).Name == "Save")
                {
                    idxCase5 = i;
                    break;
                }
            }

            if (idxTapjoyStart < 0 || idxCase5 < 0)
            {
                throw new InvalidOperationException("MainLoader/$loadMenu$2223: Tapjoy / PlayerPrefs.Save anchors not found");
            }

            // Redirect branch targeting idxTapjoyStart to idxCase5, then remove [idxTapjoyStart..idxCase5)
            var oldStart = ins[idxTapjoyStart];
            var case5Start = ins[idxCase5];
            FwwPatches.RetargetBranches(body, oldStart, case5Start);
            while (ins[idxTapjoyStart] != case5Start)
            {
                il.Remove(ins[idxTapjoyStart]);
            }
        });
    }

    private static void PatchMainLoaderOnServiceInited(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var method = FwwPatches.FindMethod(module, "MainLoader", "OnServiceInited", p => p.Count == 2);

        // Initialize Service.user.slotId = (uint)PlayerPrefsExt.GetInt("SaveLoad.currentSlot", 0, SlotType.LoadWithoutSlot (2))
        // BEFORE OnRegisterCompleted / SendInit so Slot 0 never overwrites Slot N on startup!
        FwwPatches.EditBody(method, (body, il) =>
        {
            var first = body.Instructions[0];
            il.InsertBefore(first, il.Create(OpCodes.Ldsfld, refs.ServiceUserField));
            il.InsertBefore(first, il.Create(OpCodes.Ldstr, "SaveLoad.currentSlot"));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_I4_2)); // SlotType.LoadWithoutSlot
            il.InsertBefore(first, il.Create(OpCodes.Call, refs.PlayerPrefsExtGetInt3));
            il.InsertBefore(first, il.Create(OpCodes.Stfld, refs.UserSlotIdField));
        });
    }

    private static void PatchMainLoaderOnSlotCreated(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var method = FwwPatches.FindMethod(module, "MainLoader", "onSlotCreated", p => p.Count == 2);

        // Vanilla bug: `Service.user.properties.setValue(Misc.GetSlotKey((uint)(slots.count - 1), "PlayerLevel"), 0);`
        // double-prefixes the slot key ("0.1.PlayerLevel").
        // Fix: `Service.SetValue((uint)(Service.user.slots.count - 1), "PlayerLevel", 0.0);`
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            int idxEnd = -1;
            for (int i = 0; i < ins.Count; i++)
            {
                if (ins[i].OpCode == OpCodes.Callvirt && ((MethodReference)ins[i].Operand).Name == "setValue")
                {
                    idxEnd = i;
                    break;
                }
            }
            if (idxEnd < 0 || ins[0].OpCode != OpCodes.Ldsfld || ((FieldReference)ins[0].Operand).Name != "user")
            {
                throw new InvalidOperationException("MainLoader.onSlotCreated: initial properties.setValue(GetSlotKey(...)) not found");
            }

            var after = ins[idxEnd + 1];
            while (ins[0] != after)
            {
                il.Remove(ins[0]);
            }

            il.InsertBefore(after, il.Create(OpCodes.Ldsfld, refs.ServiceUserField));
            il.InsertBefore(after, il.Create(OpCodes.Ldfld, refs.UserSlotsField));
            il.InsertBefore(after, il.Create(OpCodes.Callvirt, refs.SlotsGetCount));
            il.InsertBefore(after, il.Create(OpCodes.Ldc_I4_1));
            il.InsertBefore(after, il.Create(OpCodes.Sub));
            il.InsertBefore(after, il.Create(OpCodes.Ldstr, "PlayerLevel"));
            il.InsertBefore(after, il.Create(OpCodes.Ldc_R8, 0.0));
            il.InsertBefore(after, il.Create(OpCodes.Call, refs.ServiceSetValue));
        });
    }

    private static void PatchMainLoaderOnGameCenterAuth(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var method = FwwPatches.FindMethod(module, "MainLoader", "onGameCenterAuth", p => p.Count == 2);

        // Hydrate `Service.user.slots.getSlots()` right before `Service.CreateSlot(...)` so `slots.count` is never stale 0.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            Instruction? anchor = null;
            for (int i = 0; i < ins.Count; i++)
            {
                if (ins[i].OpCode == OpCodes.Ldstr && (string)ins[i].Operand == "Auto")
                {
                    anchor = ins[i];
                    break;
                }
            }

            if (anchor == null)
            {
                throw new InvalidOperationException("MainLoader.onGameCenterAuth: \"Auto\" anchor not found");
            }

            var hydrateStart = il.Create(OpCodes.Ldsfld, refs.ServiceUserField);
            FwwPatches.RetargetBranches(body, anchor, hydrateStart);
            il.InsertBefore(anchor, hydrateStart);
            il.InsertBefore(anchor, il.Create(OpCodes.Ldfld, refs.UserSlotsField));
            il.InsertBefore(anchor, il.Create(OpCodes.Callvirt, refs.SlotsGetSlots));
            il.InsertBefore(anchor, il.Create(OpCodes.Pop));
        });
    }

    private static void PatchShopMainOnEnabledSkipGoogleIab(ModuleDefinition module)
    {
        var method = FwwPatches.FindMethod(module, "ShopMain", "OnEnabled", p => p.Count == 0);

        // Remove dead GoogleIAB.init(Keys.googlePlayKey) (Billing v3 discontinued 2021 + Android 12 implicit service intent error).
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            bool patched = false;
            for (int i = 1; i < ins.Count; i++)
            {
                if (ins[i].OpCode == OpCodes.Call && ((MethodReference)ins[i].Operand).Name == "init"
                    && ((MethodReference)ins[i].Operand).DeclaringType.Name == "GoogleIAB"
                    && ins[i - 1].OpCode == OpCodes.Call && ((MethodReference)ins[i - 1].Operand).Name == "get_googlePlayKey")
                {
                    var oldStart = ins[i - 1];
                    var after = ins[i + 1];
                    FwwPatches.RetargetBranches(body, oldStart, after);
                    il.Remove(ins[i]);
                    il.Remove(ins[i - 1]);
                    patched = true;
                    break;
                }
            }
            if (!patched)
            {
                throw new InvalidOperationException("ShopMain.OnEnabled: GoogleIAB.init(Keys.googlePlayKey) not found");
            }
        });
    }

    private static void PatchShopMainBuyItemBillingGuard(ModuleDefinition module)
    {
        var shopType = FwwPatches.FindType(module, "ShopMain");
        var method = FwwPatches.FindMethod(shopType, "buyItem", p => p.Count == 2);
        var billingField = FwwPatches.FindField(shopType, "billingSupported");
        var needInternet = FwwPatches.FindMethod(shopType, "NeedInternet", p => p.Count == 0);

        // Guard `if (!billingSupported) { NeedInternet(); return; }` so waitingWin never locks the screen permanently.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var first = body.Instructions[0];
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, billingField));
            il.InsertBefore(first, il.Create(OpCodes.Brtrue, first));
            il.InsertBefore(first, il.Create(OpCodes.Call, needInternet));
            il.InsertBefore(first, il.Create(OpCodes.Ret));
        });
    }

    private static void PatchUpgradesSpecialOnHide(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var type = FwwPatches.FindType(module, "UpgradesSpecial");
        var method = FwwPatches.FindMethod(type, "OnHide", p => p.Count == 0);
        var windowShopField = FwwPatches.FindField(type, "windowShop");
        var winDestroy = FwwPatches.FindMethod(module, "Window", "destroy", p => p.Count == 0);

        // Also destroy windowShop if non-null so leaving Upgrades never leaks the special-shop NGUI window.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ret = body.Instructions[body.Instructions.Count - 1];
            var checkStart = il.Create(OpCodes.Ldarg_0);
            FwwPatches.RetargetBranches(body, ret, checkStart);

            il.InsertBefore(ret, checkStart);
            il.InsertBefore(ret, il.Create(OpCodes.Ldfld, windowShopField));
            il.InsertBefore(ret, il.Create(OpCodes.Ldnull));
            il.InsertBefore(ret, il.Create(OpCodes.Call, refs.UnityObjOpInequality));
            il.InsertBefore(ret, il.Create(OpCodes.Brfalse, ret));
            il.InsertBefore(ret, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(ret, il.Create(OpCodes.Ldfld, windowShopField));
            il.InsertBefore(ret, il.Create(OpCodes.Callvirt, winDestroy));
        });
    }

    private static void PatchUpgradesSpecialBuySpecialItem(ModuleDefinition module)
    {
        var type = FwwPatches.FindType(module, "UpgradesSpecial");
        var method = FwwPatches.FindMethod(type, "buySpecialItem", p => p.Count == 1);
        var instanceField = FwwPatches.FindField(type, "instance");

        // Set `UpgradesSpecial.instance = this;` BEFORE calling `ShopMain.BuySpecialItem(item.item)`
        // so synchronous/fast callbacks never hit null `instance`.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var first = body.Instructions[0];
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Stsfld, instanceField));
        });
    }

    private static void PatchUpgradesSpecialOnRegisterUser(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var type = FwwPatches.FindType(module, "UpgradesSpecial");
        var method = FwwPatches.FindMethod(type, "onRegisterUser", p => p.Count == 2);
        var instanceField = FwwPatches.FindField(type, "instance");
        var curShopField = FwwPatches.FindField(type, "currentShopItemSpecial");

        // Guard `if (instance != null && currentShopItemSpecial != null)` before calling `instance.buySpecialVisual()`.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            var ret = ins[ins.Count - 1];
            Instruction? anchor = null;
            for (int i = 0; i < ins.Count - 1; i++)
            {
                if (ins[i].OpCode == OpCodes.Ldsfld && ((FieldReference)ins[i].Operand).Name == "instance"
                    && ins[i + 1].OpCode == OpCodes.Callvirt && ((MethodReference)ins[i + 1].Operand).Name == "buySpecialVisual")
                {
                    anchor = ins[i];
                    break;
                }
            }

            if (anchor == null)
            {
                throw new InvalidOperationException("UpgradesSpecial.onRegisterUser: instance.buySpecialVisual() not found");
            }

            var guardStart = il.Create(OpCodes.Ldsfld, instanceField);
            FwwPatches.RetargetBranches(body, anchor, guardStart);

            il.InsertBefore(anchor, guardStart);
            il.InsertBefore(anchor, il.Create(OpCodes.Ldnull));
            il.InsertBefore(anchor, il.Create(OpCodes.Call, refs.UnityObjOpEquality));
            il.InsertBefore(anchor, il.Create(OpCodes.Brtrue, ret));

            il.InsertBefore(anchor, il.Create(OpCodes.Ldsfld, curShopField));
            il.InsertBefore(anchor, il.Create(OpCodes.Ldnull));
            il.InsertBefore(anchor, il.Create(OpCodes.Call, refs.UnityObjOpEquality));
            il.InsertBefore(anchor, il.Create(OpCodes.Brtrue, ret));
        });
    }

    private static void PatchUpgradesPlatformUnitBuyUnitDo(ModuleDefinition module)
    {
        var upuType = FwwPatches.FindType(module, "UpgradesPlatformUnit");
        var upType = FwwPatches.FindType(module, "UpgradesPlatform");
        var umType = FwwPatches.FindType(module, "UpgradesMain");
        var usType = FwwPatches.FindType(module, "UpgradesSpecial");

        var method = FwwPatches.FindMethod(upuType, "BuyUnitDo", p => p.Count == 1 && p[0].ParameterType.Name == "PlayerResources");
        var platformField = FwwPatches.FindField(upuType, "platform");
        var mainField = FwwPatches.FindField(upType, "main");
        var upgradesSpecialField = FwwPatches.FindField(umType, "upgradesSpecial");
        var itemField = FwwPatches.FindField(upuType, "item");
        var setUnit = FwwPatches.FindMethod(usType, "setUnit", p => p.Count == 1);

        // Refresh the special-ability panel immediately upon buying a unit so `+` slots unlock without swiping away!
        FwwPatches.EditBody(method, (body, il) =>
        {
            var anchor = body.Instructions.FirstOrDefault(
                ins => ins.OpCode == OpCodes.Stfld && ((FieldReference)ins.Operand).Name == "currentSelectedIndex")
                ?? throw new InvalidOperationException("UpgradesPlatformUnit.BuyUnitDo: currentSelectedIndex store not found");

            var after = anchor.Next!;
            il.InsertBefore(after, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(after, il.Create(OpCodes.Ldfld, platformField));
            il.InsertBefore(after, il.Create(OpCodes.Ldfld, mainField));
            il.InsertBefore(after, il.Create(OpCodes.Ldfld, upgradesSpecialField));
            il.InsertBefore(after, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(after, il.Create(OpCodes.Ldfld, itemField));
            il.InsertBefore(after, il.Create(OpCodes.Callvirt, setUnit));
        });
    }

    private static void PatchUpgradesPlatformUnitOnShowDeadlock(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var upuType = FwwPatches.FindType(module, "UpgradesPlatformUnit");
        var genType = upuType.NestedTypes.Single(t => t.Name == "$OnShow$2069");
        var enumType = genType.NestedTypes.Single(t => t.Name == "$");
        var method = FwwPatches.FindMethod(enumType, "MoveNext", p => p.Count == 0);
        var selfField = FwwPatches.FindField(enumType, "$self_$2075");
        var objField = FwwPatches.FindField(upuType, "obj");
        var hidedField = FwwPatches.FindField(upuType, "hided");

        // Vanilla deadlock in case 2: `if (self.hided) { yield return null; }` waits forever when an already-bought
        // unit runs OnShow while hided==true. Fix: `if (self.hided) { self.obj.SetActive(true); self.hided = false; }`.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            int idx = -1;
            for (int i = 0; i <= ins.Count - 5; i++)
            {
                if (FwwPatches.IsLdargThis(ins[i], body)
                    && ins[i + 1].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 1].Operand).Name == "$self_$2075"
                    && ins[i + 2].OpCode == OpCodes.Ldfld && ((FieldReference)ins[i + 2].Operand).Name == "hided"
                    && FwwPatches.IsIntConst(ins[i + 3], 1)
                    && ins[i + 4].OpCode == OpCodes.Beq)
                {
                    idx = i;
                    break;
                }
            }

            if (idx < 0)
            {
                throw new InvalidOperationException("UpgradesPlatformUnit/$OnShow$2069: `if (hided) yield` pattern not found");
            }

            var fallThrough = ins[idx + 5];
            // Flip `ldc.i4 1; beq yieldState2` -> `brfalse fallThrough; self.obj.SetActive(true); self.hided = false;`
            il.Remove(ins[idx + 3]);
            ins[idx + 3].OpCode = OpCodes.Brfalse;
            ins[idx + 3].Operand = fallThrough;

            il.InsertBefore(fallThrough, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(fallThrough, il.Create(OpCodes.Ldfld, selfField));
            il.InsertBefore(fallThrough, il.Create(OpCodes.Ldfld, objField));
            il.InsertBefore(fallThrough, il.Create(OpCodes.Ldc_I4_1));
            il.InsertBefore(fallThrough, il.Create(OpCodes.Callvirt, refs.GameObjectSetActive));

            il.InsertBefore(fallThrough, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(fallThrough, il.Create(OpCodes.Ldfld, selfField));
            il.InsertBefore(fallThrough, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(fallThrough, il.Create(OpCodes.Stfld, hidedField));
        });
    }

    private static void PatchUpgradesMainBranchSelectGuard(ModuleDefinition module, string methodName)
    {
        var type = FwwPatches.FindType(module, "UpgradesMain");
        var method = FwwPatches.FindMethod(type, methodName, p => p.Count == 0);
        var selectField = FwwPatches.FindField(type, "selectInProgress");
        var switchField = FwwPatches.FindField(type, "switchInProgress");

        // Guard `if (selectInProgress || switchInProgress) return;` (prevents swipe-desync locking pedestals).
        FwwPatches.EditBody(method, (body, il) =>
        {
            var first = body.Instructions[0];
            var ret = body.Instructions[body.Instructions.Count - 1];
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, selectField));
            il.InsertBefore(first, il.Create(OpCodes.Brtrue, ret));
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, switchField));
            il.InsertBefore(first, il.Create(OpCodes.Brtrue, ret));
        });
    }

    private static void PatchMenuPointsCenterToMap(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var mpType = FwwPatches.FindType(module, "MenuPoints");
        var method = FwwPatches.FindMethod(mpType, "centerToMap", p => p.Count == 0);
        var dragPanelField = FwwPatches.FindField(mpType, "dragPanel");

        // Guard `if (dragPanel == null || dragPanel.bounds.size.x <= 0f) return;` (prevents NaN scroll offset).
        FwwPatches.EditBody(method, (body, il) =>
        {
            var first = body.Instructions[0];
            var ret = body.Instructions[body.Instructions.Count - 1];
            var getBounds = body.Instructions
                .Where(i => i.OpCode == OpCodes.Callvirt && ((MethodReference)i.Operand).Name == "get_bounds")
                .Select(i => (MethodReference)i.Operand)
                .FirstOrDefault()
                ?? throw new InvalidOperationException("MenuPoints.centerToMap: get_bounds ref not found");
            var getSize = body.Instructions
                .Where(i => i.OpCode == OpCodes.Call && ((MethodReference)i.Operand).Name == "get_size")
                .Select(i => (MethodReference)i.Operand)
                .FirstOrDefault()
                ?? throw new InvalidOperationException("MenuPoints.centerToMap: Bounds.get_size ref not found");
            var vec3X = body.Instructions
                .Where(i => i.OpCode == OpCodes.Ldfld && ((FieldReference)i.Operand).Name == "x")
                .Select(i => (FieldReference)i.Operand)
                .FirstOrDefault()
                ?? throw new InvalidOperationException("MenuPoints.centerToMap: Vector3.x ref not found");

            body.InitLocals = true;
            var vBounds = new VariableDefinition(getBounds.ReturnType);
            body.Variables.Add(vBounds);

            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, dragPanelField));
            il.InsertBefore(first, il.Create(OpCodes.Ldnull));
            il.InsertBefore(first, il.Create(OpCodes.Call, refs.UnityObjOpEquality));
            il.InsertBefore(first, il.Create(OpCodes.Brtrue, ret));

            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, dragPanelField));
            il.InsertBefore(first, il.Create(OpCodes.Callvirt, getBounds));
            il.InsertBefore(first, il.Create(OpCodes.Stloc, vBounds));
            il.InsertBefore(first, il.Create(OpCodes.Ldloca, vBounds));
            il.InsertBefore(first, il.Create(OpCodes.Call, getSize));
            il.InsertBefore(first, il.Create(OpCodes.Ldfld, vec3X));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_R4, 0f));
            il.InsertBefore(first, il.Create(OpCodes.Ble_Un, ret));
        });
    }

    private static void PatchMenuPointsShowPointNew(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var mpType = FwwPatches.FindType(module, "MenuPoints");
        var method = FwwPatches.FindMethod(mpType, "showPointNew", p => p.Count == 1);

        // Reuse TweenScale TypeReference from MenuPoints.hidePointNew
        var hideMethod = FwwPatches.FindMethod(mpType, "hidePointNew", p => p.Count == 1);
        var tweenScaleRef = hideMethod.Body.Instructions
            .Where(i => i.OpCode == OpCodes.Ldtoken && i.Operand is TypeReference tr && tr.Name == "TweenScale")
            .Select(i => (TypeReference)i.Operand)
            .FirstOrDefault()
            ?? throw new InvalidOperationException("MenuPoints.showPointNew: TweenScale TypeReference not found in hidePointNew");

        // Skip TweenScale.Begin if Active already has a TweenScale (prevents 1.1x compounding flag inflation on every updatePoints()).
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            var goVar = body.Variables.FirstOrDefault(v => v.VariableType.Name == "GameObject")
                ?? throw new InvalidOperationException("MenuPoints.showPointNew: GameObject local not found");

            Instruction? stGo = null;
            for (int i = 0; i < ins.Count; i++)
            {
                if (ins[i].OpCode == OpCodes.Stloc && ReferenceEquals(ins[i].Operand, goVar))
                {
                    stGo = ins[i];
                    break;
                }
            }
            var ret = ins[ins.Count - 1];
            if (stGo == null || ret.OpCode != OpCodes.Ret)
            {
                throw new InvalidOperationException("MenuPoints.showPointNew: stloc GameObject anchor not found");
            }

            var afterStore = stGo.Next!;
            // if (gameObject.GetComponent(typeof(TweenScale)) != null) return;
            il.InsertBefore(afterStore, il.Create(OpCodes.Ldloc, goVar));
            il.InsertBefore(afterStore, il.Create(OpCodes.Ldtoken, tweenScaleRef));
            il.InsertBefore(afterStore, il.Create(OpCodes.Call, refs.TypeGetTypeFromHandle));
            il.InsertBefore(afterStore, il.Create(OpCodes.Callvirt, refs.GameObjectGetComponent));
            il.InsertBefore(afterStore, il.Create(OpCodes.Ldnull));
            il.InsertBefore(afterStore, il.Create(OpCodes.Call, refs.UnityObjOpInequality));
            il.InsertBefore(afterStore, il.Create(OpCodes.Brtrue, ret));
        });
    }

    private static void AddSkillItemOnDisable(ModuleDefinition module)
    {
        var type = FwwPatches.FindType(module, "SkillItem");
        var procField = FwwPatches.FindField(type, "processingCompleted");

        if (type.Methods.Any(m => m.Name == "OnDisable"))
        {
            throw new InvalidOperationException("SkillItem.OnDisable already exists");
        }

        // Reset processingCompleted = false when the Skills panel disables (and kills coroutines),
        // preventing permanent freeze of completion visual if closed mid-animation.
        var onDisable = new MethodDefinition(
            "OnDisable",
            MethodAttributes.Public | MethodAttributes.Virtual | MethodAttributes.HideBySig | MethodAttributes.NewSlot,
            module.TypeSystem.Void);
        var il = onDisable.Body.GetILProcessor();
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Stfld, procField));
        il.Append(il.Create(OpCodes.Ret));
        type.Methods.Add(onDisable);
    }

    private static void PatchResolutionsExtGetHeight(ModuleDefinition module)
    {
        var method = FwwPatches.FindMethod(module, "ResolutionsExt", "GetHeight", p => p.Count == 3);

        // Guard `if (width <= 0) return 0;` (prevents DivideByZeroException).
        FwwPatches.EditBody(method, (body, il) =>
        {
            var first = body.Instructions[0];
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_1));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(first, il.Create(OpCodes.Bgt, first));
            il.InsertBefore(first, il.Create(OpCodes.Ldc_I4_0));
            il.InsertBefore(first, il.Create(OpCodes.Ret));
        });
    }

    private static void PatchSetQualitySaveSetValueQuality(ModuleDefinition module, UnityScriptBugRefs refs)
    {
        var sqType = FwwPatches.FindType(module, "SetQualitySave");
        var genType = sqType.NestedTypes.Single(t => t.Name == "$setValueQuality$1861");
        var enumType = genType.NestedTypes.Single(t => t.Name == "$");
        var method = FwwPatches.FindMethod(enumType, "MoveNext", p => p.Count == 0);
        var indexField = FwwPatches.FindField(enumType, "$index$1863");

        // Vanilla bug: case 3 waits 0.5s and NEVER calls QualitySettings.SetQualityLevel(_index)!
        FwwPatches.EditBody(method, (body, il) =>
        {
            var sw = body.Instructions.FirstOrDefault(i => i.OpCode == OpCodes.Switch)
                ?? throw new InvalidOperationException("SetQualitySave/$setValueQuality: switch not found");
            var targets = (Instruction[])sw.Operand;
            if (targets.Length < 4)
            {
                throw new InvalidOperationException($"SetQualitySave/$setValueQuality: expected >=4 switch targets, got {targets.Length}");
            }

            var case3Start = targets[3];
            var callStart = il.Create(OpCodes.Ldarg_0);
            targets[3] = callStart;
            il.InsertBefore(case3Start, callStart);
            il.InsertBefore(case3Start, il.Create(OpCodes.Ldfld, indexField));
            il.InsertBefore(case3Start, il.Create(OpCodes.Call, refs.QualitySetQualityLevel));
        });
    }

    private static void PatchSetQualitySaveUpdateRecommended(ModuleDefinition module)
    {
        var method = FwwPatches.FindMethod(module, "SetQualitySave", "updateRecommended", p => p.Count == 0);

        // Vanilla bug: `if ((num >= 22 || num <= 38) && lastIndex == 1) return;` — tautology!
        // Fix: `bge IL_00ac` -> `blt IL_00bd`, turning `||` into `&&` so hysteresis [22..38] works properly.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            bool patched = false;
            for (int i = 0; i <= ins.Count - 6; i++)
            {
                if (ins[i].OpCode == OpCodes.Ldloc
                    && FwwPatches.IsIntConst(ins[i + 1], 22)
                    && ins[i + 2].OpCode == OpCodes.Bge
                    && ins[i + 3].OpCode == OpCodes.Ldloc
                    && FwwPatches.IsIntConst(ins[i + 4], 38)
                    && ins[i + 5].OpCode == OpCodes.Bgt)
                {
                    ins[i + 2].OpCode = OpCodes.Blt;
                    ins[i + 2].Operand = ins[i + 5].Operand;
                    patched = true;
                    break;
                }
            }

            if (!patched)
            {
                throw new InvalidOperationException("SetQualitySave.updateRecommended: `(num >= 22 || num <= 38)` pattern not found");
            }
        });
    }

    private static void PatchSetQualitySaveLoad(ModuleDefinition module)
    {
        var method = FwwPatches.FindMethod(module, "SetQualitySave", "load", p => p.Count == 0);

        // Vanilla bug: `sliderValue = (qualityLevel != 0) ? (3f / (float)qualityLevel) : 0f;` (inverted!).
        // Fix: `(float)qualityLevel / 3f` (matches `Mathf.RoundToInt(value * 3f)` in setValueQuality).
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            bool patched = false;
            for (int i = 0; i <= ins.Count - 4; i++)
            {
                if (ins[i].OpCode == OpCodes.Ldc_R4 && ins[i].Operand is float f && Math.Abs(f - 3f) < 0.0001f
                    && ins[i + 1].OpCode == OpCodes.Ldloc
                    && ins[i + 2].OpCode == OpCodes.Conv_R4
                    && ins[i + 3].OpCode == OpCodes.Div)
                {
                    var locVar = (VariableDefinition)ins[i + 1].Operand;
                    var ldThree = ins[i];
                    var ldLoc = ins[i + 1];
                    var convR4 = ins[i + 2];
                    var divIns = ins[i + 3];

                    // Transform `ldc.r4 3; ldloc q; conv.r4; div` -> `ldloc q; conv.r4; ldc.r4 3; div`
                    // Keep ldThree in place as branch target by updating its opcode in-place!
                    ldThree.OpCode = OpCodes.Ldloc;
                    ldThree.Operand = locVar;
                    ldLoc.OpCode = OpCodes.Conv_R4;
                    ldLoc.Operand = null;
                    convR4.OpCode = OpCodes.Ldc_R4;
                    convR4.Operand = 3f;
                    _ = divIns;
                    patched = true;
                    break;
                }
            }

            if (!patched)
            {
                throw new InvalidOperationException("SetQualitySave.load: `3f / (float)qualityLevel` pattern not found");
            }
        });
    }

    // =========================================================================
    // Unity 4 Cross-Assembly Reference Resolution (Zero .NET 8 BCL Leakage)
    // =========================================================================

    private sealed class UnityScriptBugRefs
    {
        public TypeReference IEnumeratorType { get; }
        public TypeReference GameObjectType { get; }
        public MethodReference HashtableGetValues { get; }
        public MethodReference HashtableClear { get; }
        public MethodReference HashtableSetItem { get; }
        public MethodReference IEnumerableGetEnumerator { get; }
        public MethodReference IEnumeratorMoveNext { get; }
        public MethodReference IEnumeratorGetCurrent { get; }
        public MethodReference TypeGetTypeFromHandle { get; }
        public MethodReference UnityObjOpEquality { get; }
        public MethodReference UnityObjOpInequality { get; }
        public MethodReference UnityObjDestroy { get; }
        public MethodReference GameObjectSetActive { get; }
        public MethodReference GameObjectGetComponent { get; }
        public MethodReference MonoCancelInvoke { get; }
        public MethodReference MonoStartCoroutineAuto { get; }
        public MethodReference TimeGetTime { get; }
        public MethodReference PlayerPrefsSave { get; }
        public MethodReference QualitySetQualityLevel { get; }
        public FieldReference ServiceUserField { get; }
        public FieldReference UserSlotIdField { get; }
        public FieldReference UserSlotsField { get; }
        public MethodReference SlotsGetCount { get; }
        public MethodReference SlotsGetSlots { get; }
        public MethodReference ServiceSetValue { get; }
        public MethodReference PlayerPrefsExtGetInt3 { get; }
        public MethodReference GlobalEventsExtOnUnitDieEvent { get; }

        public UnityScriptBugRefs(ModuleDefinition target)
        {
            var resolver = target.AssemblyResolver;

            var mscorlib = resolver.Resolve(target.AssemblyReferences.Single(r => r.Name == "mscorlib")).MainModule;
            var unity = resolver.Resolve(target.AssemblyReferences.Single(r => r.Name == "UnityEngine")).MainModule;
            var fp = resolver.Resolve(target.AssemblyReferences.Single(r => r.Name == "Assembly-CSharp-firstpass")).MainModule;

            var htType = mscorlib.GetType("System.Collections.Hashtable")!;
            var ienumType = mscorlib.GetType("System.Collections.IEnumerable")!;
            var ienumrType = mscorlib.GetType("System.Collections.IEnumerator")!;
            var sysType = mscorlib.GetType("System.Type")!;

            IEnumeratorType = target.ImportReference(ienumrType);
            HashtableGetValues = target.ImportReference(htType.Methods.Single(m => m.Name == "get_Values" && m.Parameters.Count == 0));
            HashtableClear = target.ImportReference(htType.Methods.Single(m => m.Name == "Clear" && m.Parameters.Count == 0));
            HashtableSetItem = target.ImportReference(htType.Methods.Single(m => m.Name == "set_Item" && m.Parameters.Count == 2));
            IEnumerableGetEnumerator = target.ImportReference(ienumType.Methods.Single(m => m.Name == "GetEnumerator" && m.Parameters.Count == 0));
            IEnumeratorMoveNext = target.ImportReference(ienumrType.Methods.Single(m => m.Name == "MoveNext" && m.Parameters.Count == 0));
            IEnumeratorGetCurrent = target.ImportReference(ienumrType.Methods.Single(m => m.Name == "get_Current" && m.Parameters.Count == 0));
            TypeGetTypeFromHandle = target.ImportReference(sysType.Methods.Single(m => m.Name == "GetTypeFromHandle" && m.Parameters.Count == 1));

            var uObjType = unity.GetType("UnityEngine.Object")!;
            var goType = unity.GetType("UnityEngine.GameObject")!;
            var monoType = unity.GetType("UnityEngine.MonoBehaviour")!;
            var timeType = unity.GetType("UnityEngine.Time")!;
            var ppType = unity.GetType("UnityEngine.PlayerPrefs")!;
            var qsType = unity.GetType("UnityEngine.QualitySettings")!;

            GameObjectType = target.ImportReference(goType);
            UnityObjOpEquality = target.ImportReference(uObjType.Methods.Single(m => m.Name == "op_Equality" && m.Parameters.Count == 2));
            UnityObjOpInequality = target.ImportReference(uObjType.Methods.Single(m => m.Name == "op_Inequality" && m.Parameters.Count == 2));
            UnityObjDestroy = target.ImportReference(uObjType.Methods.Single(m => m.Name == "Destroy" && m.Parameters.Count == 1));
            GameObjectSetActive = target.ImportReference(goType.Methods.Single(m => m.Name == "SetActive" && m.Parameters.Count == 1));
            GameObjectGetComponent = target.ImportReference(goType.Methods.Single(m => m.Name == "GetComponent" && m.Parameters.Count == 1 && m.Parameters[0].ParameterType.Name == "Type"));
            MonoCancelInvoke = target.ImportReference(monoType.Methods.Single(m => m.Name == "CancelInvoke" && m.Parameters.Count == 0));
            MonoStartCoroutineAuto = target.ImportReference(monoType.Methods.Single(m => m.Name == "StartCoroutine_Auto" && m.Parameters.Count == 1));
            TimeGetTime = target.ImportReference(timeType.Methods.Single(m => m.Name == "get_time" && m.Parameters.Count == 0));
            PlayerPrefsSave = target.ImportReference(ppType.Methods.Single(m => m.Name == "Save" && m.Parameters.Count == 0));
            QualitySetQualityLevel = target.ImportReference(qsType.Methods.Single(m => m.Name == "SetQualityLevel" && m.Parameters.Count == 1 && m.Parameters[0].ParameterType.Name == "Int32"));

            var svcType = fp.GetType("MEService.Service")!;
            var userType = fp.GetType("MEService.User")!;
            var slotsType = userType.NestedTypes.Single(t => t.Name == "Slots");
            var ppExtType = fp.GetType("PlayerPrefsExt")!;
            var geExtType = fp.GetType("GlobalEventsExt")!;

            ServiceUserField = target.ImportReference(svcType.Fields.Single(f => f.Name == "user"));
            UserSlotIdField = target.ImportReference(userType.Fields.Single(f => f.Name == "slotId"));
            UserSlotsField = target.ImportReference(userType.Fields.Single(f => f.Name == "slots"));
            SlotsGetCount = target.ImportReference(slotsType.Methods.Single(m => m.Name == "get_count" && m.Parameters.Count == 0));
            SlotsGetSlots = target.ImportReference(slotsType.Methods.Single(m => m.Name == "getSlots" && m.Parameters.Count == 0));
            ServiceSetValue = target.ImportReference(svcType.Methods.Single(m => m.Name == "SetValue" && m.Parameters.Count == 3));
            PlayerPrefsExtGetInt3 = target.ImportReference(ppExtType.Methods.Single(m => m.Name == "GetInt" && m.Parameters.Count == 3));
            GlobalEventsExtOnUnitDieEvent = target.ImportReference(geExtType.Methods.Single(m => m.Name == "OnUnitDieEvent" && m.Parameters.Count == 3));
        }
    }
}
