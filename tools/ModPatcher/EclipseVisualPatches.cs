using Mono.Cecil;
using Mono.Cecil.Cil;
using Mono.Cecil.Rocks;

namespace ModPatcher;

/// <summary>
/// LOCK-03 Whitelisted Pure-Visual &amp; KİLİT-5 Kinetic IL Patches ("Tutulma &amp; İçten Yanma" — Katman A v2.4, Faz 1..5).
/// Zero touch to gameplay, economy, map logic, or any of the 31 VANILLA_GUARD_US methods.
/// Strictly imports all types/methods from Unity 4 Mono 2.0 (mscorlib 2.0.5.0 / UnityEngine v4.3.3f1 / firstpass).
/// </summary>
internal static class EclipseVisualPatches
{
    public static List<string> Apply(ModuleDefinition module)
    {
        var vrefs = new EclipseUnity4Refs(module);
        var patched = new List<string>();

        // 1. Players.getEclipseColor(int) + Players.getColor(int)
        var getEclipseColor = AddPlayersGetEclipseColor(module, vrefs);
        patched.Add("Players.getEclipseColor");
        PatchPlayersGetColor(module, getEclipseColor);
        patched.Add("Players.getColor");

        // 2. FxGateA_Add.resolveOwnerPlayerId() + FxGateA_Add.LateUpdate()
        var resolveOwner = AddFxGateResolveOwnerPlayerId(module, vrefs);
        patched.Add("FxGateA_Add.resolveOwnerPlayerId");
        PatchFxGateLateUpdate(module, vrefs, resolveOwner, getEclipseColor);
        patched.Add("FxGateA_Add.LateUpdate");

        // 3. LinkerVillageCatchColors 6-channel x 5-faction matrix + LinkerVillageCatch + Stump Rings
        var createForPlayer = AddLinkerVillageCatchColorsFactories(module, vrefs);
        patched.Add("LinkerVillageCatchColors.buildRamp");
        patched.Add("LinkerVillageCatchColors.createForPlayer");
        PatchLinkerVillageCatch(module, vrefs, createForPlayer);
        patched.Add("LinkerVillageCatch.ensureEclipsePalette");
        patched.Add("LinkerVillageCatch.updateEclipseStumpRings");
        patched.Add("LinkerVillageCatch.OnEnable");
        patched.Add("LinkerVillageCatch.setColor");

        // 4. LOCK-01 & LOCK-04 Static Tier Material Routing (Units + 21 Towers + 3D Podium Sync)
        var getUnitMatPath = AddPlayersGetEclipseUnitMaterialPath(module, vrefs);
        patched.Add("Players.getEclipseUnitMaterialPath");
        _ = AddMaterialChangerChangeUnitBump(module, vrefs);
        patched.Add("MaterialChanger.changeUnit(int,bool)");
        var changeUnitByPath = AddMaterialChangerChangeUnitByPath(module, vrefs);
        patched.Add("MaterialChanger.changeUnitByPath");
        PatchUnitMainSetupMaterialBump(module, vrefs, getUnitMatPath, changeUnitByPath);
        patched.Add("UnitMain.setupMaterial(int,bool)");

        var applyTowerMatToObj = AddBuildingMainTowerMaterialHelpers(module, vrefs);
        patched.Add("BuildingMain.applyTowerMaterialToObject");
        patched.Add("BuildingMain.applyEclipseTowerMaterial");
        PatchUpgradesPlatformUnitCreateUnit(module, vrefs, applyTowerMatToObj);
        patched.Add("UpgradesPlatformUnit.createUnit");

        // 5. ItemWindow.updateLight() + GateButton.lockBuild()
        PatchItemWindowUpdateLight(module, vrefs);
        patched.Add("ItemWindow.updateLight");
        PatchGateButtonLockBuild(module, vrefs);
        patched.Add("GateButton.lockBuild");

        // 6. KİLİT-5 Faz 2 UI Kinetic Locks
        PatchLinkerCastleIconSetText(module, vrefs, getEclipseColor);
        patched.Add("LinkerCastleIcon.setText");

        PatchWindowModalAndTiming(module, vrefs);
        patched.Add("Window.lockProcedure");
        patched.Add("Window.show(float,bool)");
        patched.Add("Window.hide");
        patched.Add("Window/$_doContentTween$1422/$.MoveNext");

        var getStagger = AddItemWindowGetStaggerDelay(module, vrefs);
        patched.Add("ItemWindow.getStaggerDelay");
        PatchItemWindowShowStagger(module, vrefs, getStagger);
        patched.Add("ItemWindow/$show$1541/$.MoveNext");

        var applyUpgradeStagger = AddUnitButtonApplyUpgradeStagger(module, vrefs);
        patched.Add("UnitButton.applyUpgradeStagger");
        PatchUnitButtonShowUpgradesStagger(module, applyUpgradeStagger);
        patched.Add("UnitButton.showUpgrades");

        // 7. KİLİT-5 & VETO-11 Faz 3 0.40s Cold Silver-Ash (#C8D0DC) Ambush Rune Telegraph
        var spawnRune = AddNeutralBotSpawnSilverAshRuneWarning(module, vrefs);
        patched.Add("NeutralBot.spawnSilverAshRuneWarning");
        _ = AddNeutralBotAnimationKillTelegraph(module, vrefs, spawnRune);
        patched.Add("NeutralBotAnimationKill.OnAnimationTelegraph");
        PatchNeutralBotAmbushHooks(module, vrefs, spawnRune);
        patched.Add("NeutralBotTrigger.OnTrigger");
        patched.Add("NeutralBotRadius.OnCondition");

        // 8. Faz 4 Castles (Hearth, 4-Stage Anti-Buff Shrinking Damage, 3-Phase Collapse)
        PatchBuildingMainCastleAndTurretHooks(module, vrefs);
        patched.Add("BuildingMain.updateEclipseCastleState");
        patched.Add("BuildingMain.playEclipseCastleCollapse");
        patched.Add("BuildingMain.startTurret");
        patched.Add("BuildingMain.initBuilding");
        patched.Add("BuildingMain.updateLifes");
        patched.Add("BuildingMain.updateParticlesFire");
        patched.Add("BuildingMain.unitInside");
        patched.Add("BuildingMain.destroyRPC");

        // 9. Faz 4 Gates (EASE-CARBON-SETTLE + GateChainSeal) & BuildingPlace 10.0s RebuildAshVortex
        PatchTurretGateKineticAndSeal(module, vrefs);
        patched.Add("TurretGate.updateEclipseGateSeal");
        patched.Add("TurretGate.setVectors");
        patched.Add("TurretGate.start");
        patched.Add("TurretGate.open");
        patched.Add("TurretGate.close");

        PatchBuildingPlaceAshVortex(module, vrefs);
        patched.Add("BuildingPlace.spawnEclipseAshVortex");
        patched.Add("BuildingPlace.Update");
        patched.Add("BuildingPlace.onDestroy");

        // 10. Faz 4 Villages (Saw_Mill Stop/Play on Player 0 vs >0 + 420ms Corona Capture Pulse)
        PatchVillageMainSawmillAndPulse(module, vrefs, getEclipseColor);
        patched.Add("VillageMain.updateEclipseSawmillState");
        patched.Add("VillageMain.playEclipseCapturePulse");
        patched.Add("VillageMain.OnLateLoad");
        patched.Add("VillageMain.setCatchedRPC");

        // 11. Faz 4 Trebuchet (reload 0.52s 1.0x->1.5x charge + hit 0.38s release flash; Trebuchet.fire UNTOUCHED!)
        PatchTrebuchetReloadAndHit(module, vrefs);
        patched.Add("Trebuchet.spawnEclipseChargeHalo");
        patched.Add("Trebuchet.spawnEclipseReleaseFlash");
        patched.Add("Trebuchet.reload");
        patched.Add("Trebuchet.hit");

        // 12. Faz 4 SpecialEffect.Play (faction color + Effect2 3.5s EclipseCrownMat seal at +16m)
        PatchSpecialEffectPlay(module, vrefs, getEclipseColor);
        patched.Add("SpecialEffect.spawnEclipseCrownSeal");
        patched.Add("SpecialEffect.Play");

        // 13. Faz 4 UnitAura (EclipseAuraQuad Speed/Damage/Shield + 18 deg/s Damage rotation) & UnitSpecial.showSpecial
        PatchUnitAuraVisuals(module, vrefs);
        patched.Add("UnitAura.init");
        patched.Add("UnitAura.Update");

        PatchUnitSpecialShowSpecial(module, vrefs);
        patched.Add("UnitSpecial.showSpecial");

        // 14. Faz 5 Campaign Map Nodes (MenuPoints.setPointDisabled ldc.i4.2->0 + MenuPoints.showPointNew 1.54s / 1.035x)
        PatchMenuPointsCampaignNodes(module);
        patched.Add("MenuPoints.setPointDisabled");
        patched.Add("MenuPoints.showPointNew");

        return patched;
    }

    private static void EditBody(MethodDefinition method, Action<MethodBody, ILProcessor> edit)
    {
        var body = method.Body ?? throw new InvalidOperationException($"Method has no body: {method.FullName}");
        body.SimplifyMacros();
        var il = body.GetILProcessor();
        edit(body, il);
        body.OptimizeMacros();
    }

    private static void AppendBeforeFinalReturn(MethodBody body, ILProcessor il, IReadOnlyList<Instruction> seq)
    {
        if (seq.Count == 0)
            return;
        var finalRet = body.Instructions.LastOrDefault(i => i.OpCode == OpCodes.Ret)
            ?? throw new InvalidOperationException("Final Ret instruction not found");
        var firstNew = seq[0];
        foreach (var ins in body.Instructions)
        {
            if (ReferenceEquals(ins.Operand, finalRet))
            {
                ins.Operand = firstNew;
            }
            else if (ins.Operand is Instruction[] targets)
            {
                for (int k = 0; k < targets.Length; k++)
                {
                    if (ReferenceEquals(targets[k], finalRet))
                        targets[k] = firstNew;
                }
            }
        }
        foreach (var eh in body.ExceptionHandlers)
        {
            if (ReferenceEquals(eh.TryEnd, finalRet))
                eh.TryEnd = firstNew;
            if (ReferenceEquals(eh.HandlerEnd, finalRet))
                eh.HandlerEnd = firstNew;
        }
        foreach (var ins in seq)
            il.InsertBefore(finalRet, ins);
    }

    private static Instruction[] EmitNewColor(ILProcessor il, MethodReference colorCtor4, float r, float g, float b, float a) =>
    [
        il.Create(OpCodes.Ldc_R4, r),
        il.Create(OpCodes.Ldc_R4, g),
        il.Create(OpCodes.Ldc_R4, b),
        il.Create(OpCodes.Ldc_R4, a),
        il.Create(OpCodes.Newobj, colorCtor4),
    ];

    private static Instruction[] EmitNewVec3(ILProcessor il, MethodReference vec3Ctor3, float x, float y, float z) =>
    [
        il.Create(OpCodes.Ldc_R4, x),
        il.Create(OpCodes.Ldc_R4, y),
        il.Create(OpCodes.Ldc_R4, z),
        il.Create(OpCodes.Newobj, vec3Ctor3),
    ];

    private static MethodDefinition AddPlayersGetEclipseColor(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var playersType = FwwPatches.FindType(module, "Players");
        var method = new MethodDefinition(
            "getEclipseColor",
            MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig,
            vrefs.ColorType);
        method.Parameters.Add(new ParameterDefinition("playerId", ParameterAttributes.None, module.TypeSystem.Int32));

        var body = new MethodBody(method) { InitLocals = true };
        var il = body.GetILProcessor();

        var lblP2 = il.Create(OpCodes.Nop);
        var lblP3 = il.Create(OpCodes.Nop);
        var lblP4 = il.Create(OpCodes.Nop);
        var lblP5 = il.Create(OpCodes.Nop);
        var lblDefault = il.Create(OpCodes.Nop);

        // Player 1: White-Gold #FFD470
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Bne_Un, lblP2));
        foreach (var ins in EmitNewColor(il, vrefs.ColorCtor4, 1.0f, 0.8313726f, 0.4392157f, 1.0f))
            il.Append(ins);
        il.Append(il.Create(OpCodes.Ret));

        // Player 2: Crimson Magma #FF1A24
        il.Append(lblP2);
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_2));
        il.Append(il.Create(OpCodes.Bne_Un, lblP3));
        foreach (var ins in EmitNewColor(il, vrefs.ColorCtor4, 1.0f, 0.1019608f, 0.1411765f, 1.0f))
            il.Append(ins);
        il.Append(il.Create(OpCodes.Ret));

        // Player 3: Silver-Ash Quartz #C8D4E3
        il.Append(lblP3);
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_3));
        il.Append(il.Create(OpCodes.Bne_Un, lblP4));
        foreach (var ins in EmitNewColor(il, vrefs.ColorCtor4, 0.7843137f, 0.8313726f, 0.8901961f, 1.0f))
            il.Append(ins);
        il.Append(il.Create(OpCodes.Ret));

        // Player 4: Warm Amber #FFB84D
        il.Append(lblP4);
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_4));
        il.Append(il.Create(OpCodes.Bne_Un, lblP5));
        foreach (var ins in EmitNewColor(il, vrefs.ColorCtor4, 1.0f, 0.7215686f, 0.3019608f, 1.0f))
            il.Append(ins);
        il.Append(il.Create(OpCodes.Ret));

        // Player 5: Cold Silver-Ash #C8D0DC
        il.Append(lblP5);
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_5));
        il.Append(il.Create(OpCodes.Bne_Un, lblDefault));
        foreach (var ins in EmitNewColor(il, vrefs.ColorCtor4, 0.7843137f, 0.8156863f, 0.8627451f, 1.0f))
            il.Append(ins);
        il.Append(il.Create(OpCodes.Ret));

        // Default / Player 0: Cold Ash #202328
        il.Append(lblDefault);
        foreach (var ins in EmitNewColor(il, vrefs.ColorCtor4, 0.1254902f, 0.1372549f, 0.1568628f, 1.0f))
            il.Append(ins);
        il.Append(il.Create(OpCodes.Ret));

        body.OptimizeMacros();
        method.Body = body;
        playersType.Methods.Add(method);
        return method;
    }

    private static void PatchPlayersGetColor(ModuleDefinition module, MethodDefinition getEclipseColor)
    {
        var getColor = FwwPatches.FindMethod(module, "Players", "getColor", p => p.Count == 1 && p[0].ParameterType.Name == "Int32");
        var body = new MethodBody(getColor) { InitLocals = false };
        var il = body.GetILProcessor();
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Call, getEclipseColor));
        il.Append(il.Create(OpCodes.Ret));
        body.OptimizeMacros();
        getColor.Body = body;
    }

    private static MethodDefinition AddFxGateResolveOwnerPlayerId(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var fxType = FwwPatches.FindType(module, "FxGateA_Add");
        var turretInfoType = FwwPatches.FindType(module, "TurretInfo");
        var buildingMainType = FwwPatches.FindType(module, "BuildingMain");
        var villageMainType = FwwPatches.FindType(module, "VillageMain");
        var unitMainType = FwwPatches.FindType(module, "UnitMain");

        var tiPlayerId = FwwPatches.FindField(turretInfoType, "playerId");
        var bmPlayerId = FwwPatches.FindField(buildingMainType, "playerId");
        var vmPlayerId = FwwPatches.FindField(villageMainType, "playerId");
        var umPlayerId = FwwPatches.FindField(unitMainType, "playerId");

        var method = new MethodDefinition(
            "resolveOwnerPlayerId",
            MethodAttributes.Private | MethodAttributes.HideBySig,
            module.TypeSystem.Int32);

        var body = new MethodBody(method) { InitLocals = true };
        var locTr = new VariableDefinition(vrefs.TransformType);
        var locTi = new VariableDefinition(turretInfoType);
        var locBm = new VariableDefinition(buildingMainType);
        var locVm = new VariableDefinition(villageMainType);
        var locUm = new VariableDefinition(unitMainType);
        body.Variables.Add(locTr);
        body.Variables.Add(locTi);
        body.Variables.Add(locBm);
        body.Variables.Add(locVm);
        body.Variables.Add(locUm);

        var il = body.GetILProcessor();
        var loopCheck = il.Create(OpCodes.Nop);
        var loopBody = il.Create(OpCodes.Nop);
        var checkBm = il.Create(OpCodes.Nop);
        var checkVm = il.Create(OpCodes.Nop);
        var checkUm = il.Create(OpCodes.Nop);
        var stepParent = il.Create(OpCodes.Nop);

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Call, vrefs.ComponentGetTransform));
        il.Append(il.Create(OpCodes.Stloc, locTr));
        il.Append(il.Create(OpCodes.Br, loopCheck));

        il.Append(loopBody);
        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Ldtoken, turretInfoType));
        il.Append(il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetComponentByType));
        il.Append(il.Create(OpCodes.Isinst, turretInfoType));
        il.Append(il.Create(OpCodes.Stloc, locTi));
        il.Append(il.Create(OpCodes.Ldloc, locTi));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, checkBm));
        il.Append(il.Create(OpCodes.Ldloc, locTi));
        il.Append(il.Create(OpCodes.Ldfld, tiPlayerId));
        il.Append(il.Create(OpCodes.Ret));

        il.Append(checkBm);
        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Ldtoken, buildingMainType));
        il.Append(il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetComponentByType));
        il.Append(il.Create(OpCodes.Isinst, buildingMainType));
        il.Append(il.Create(OpCodes.Stloc, locBm));
        il.Append(il.Create(OpCodes.Ldloc, locBm));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, checkVm));
        il.Append(il.Create(OpCodes.Ldloc, locBm));
        il.Append(il.Create(OpCodes.Ldfld, bmPlayerId));
        il.Append(il.Create(OpCodes.Ret));

        il.Append(checkVm);
        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Ldtoken, villageMainType));
        il.Append(il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetComponentByType));
        il.Append(il.Create(OpCodes.Isinst, villageMainType));
        il.Append(il.Create(OpCodes.Stloc, locVm));
        il.Append(il.Create(OpCodes.Ldloc, locVm));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, checkUm));
        il.Append(il.Create(OpCodes.Ldloc, locVm));
        il.Append(il.Create(OpCodes.Ldfld, vmPlayerId));
        il.Append(il.Create(OpCodes.Ret));

        il.Append(checkUm);
        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Ldtoken, unitMainType));
        il.Append(il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetComponentByType));
        il.Append(il.Create(OpCodes.Isinst, unitMainType));
        il.Append(il.Create(OpCodes.Stloc, locUm));
        il.Append(il.Create(OpCodes.Ldloc, locUm));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, stepParent));
        il.Append(il.Create(OpCodes.Ldloc, locUm));
        il.Append(il.Create(OpCodes.Ldfld, umPlayerId));
        il.Append(il.Create(OpCodes.Ret));

        il.Append(stepParent);
        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformGetParent));
        il.Append(il.Create(OpCodes.Stloc, locTr));

        il.Append(loopCheck);
        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brtrue, loopBody));

        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Ret));

        body.OptimizeMacros();
        method.Body = body;
        fxType.Methods.Add(method);
        return method;
    }

    private static void PatchFxGateLateUpdate(
        ModuleDefinition module,
        EclipseUnity4Refs vrefs,
        MethodDefinition resolveOwner,
        MethodDefinition getEclipseColor)
    {
        var method = FwwPatches.FindMethod(module, "FxGateA_Add", "LateUpdate", p => p.Count == 0);
        EditBody(method, (body, il) =>
        {
            body.InitLocals = true;
            var redCall = body.Instructions.FirstOrDefault(
                ins => ins.OpCode == OpCodes.Call && ins.Operand is MethodReference mr && mr.Name == "get_red" && mr.DeclaringType.Name == "Color")
                ?? throw new InvalidOperationException("FxGateA_Add.LateUpdate: Color.get_red call not found");

            var locOwnerColor = new VariableDefinition(vrefs.ColorType);
            body.Variables.Add(locOwnerColor);

            var entry = body.Instructions[0];
            il.InsertBefore(entry, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(entry, il.Create(OpCodes.Call, resolveOwner));
            il.InsertBefore(entry, il.Create(OpCodes.Call, getEclipseColor));
            il.InsertBefore(entry, il.Create(OpCodes.Stloc, locOwnerColor));

            il.Replace(redCall, il.Create(OpCodes.Ldloc, locOwnerColor));
        });
    }

    // =========================================================================
    // 3. Faz 4: 6-Channel x 5-Faction LinkerVillageCatchColors Matrix + Stump Rings
    // =========================================================================

    private static MethodDefinition AddLinkerVillageCatchColorsFactories(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var lvccType = FwwPatches.FindType(module, "LinkerVillageCatchColors");
        var lvccCtor = FwwPatches.FindMethod(lvccType, ".ctor", p => p.Count == 0);
        var colorArrType = new ArrayType(vrefs.ColorType);

        // buildRamp(int c0, int c1, int c2, int c3, int c4) -> unpacks 5 exact 0xRRGGBBAA keyframes into Color[5]
        var buildRamp = new MethodDefinition(
            "buildRamp",
            MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig,
            colorArrType);
        for (int k = 0; k < 5; k++)
            buildRamp.Parameters.Add(new ParameterDefinition($"c{k}", ParameterAttributes.None, module.TypeSystem.Int32));

        {
            var body = new MethodBody(buildRamp) { InitLocals = true };
            var locArr = new VariableDefinition(colorArrType);
            var locPacked = new VariableDefinition(module.TypeSystem.Int32);
            body.Variables.Add(locArr);
            body.Variables.Add(locPacked);
            var il = body.GetILProcessor();

            il.Append(il.Create(OpCodes.Ldc_I4_5));
            il.Append(il.Create(OpCodes.Newarr, vrefs.ColorType));
            il.Append(il.Create(OpCodes.Stloc, locArr));

            for (int k = 0; k < 5; k++)
            {
                il.Append(il.Create(OpCodes.Ldarg_S, buildRamp.Parameters[k]));
                il.Append(il.Create(OpCodes.Stloc, locPacked));

                il.Append(il.Create(OpCodes.Ldloc, locArr));
                il.Append(il.Create(OpCodes.Ldc_I4, k));
                il.Append(il.Create(OpCodes.Ldelema, vrefs.ColorType));

                int[] shifts = [24, 16, 8, 0];
                foreach (int sh in shifts)
                {
                    il.Append(il.Create(OpCodes.Ldloc, locPacked));
                    if (sh > 0)
                    {
                        il.Append(il.Create(OpCodes.Ldc_I4, sh));
                        il.Append(il.Create(OpCodes.Shr_Un));
                    }
                    il.Append(il.Create(OpCodes.Ldc_I4, 0xFF));
                    il.Append(il.Create(OpCodes.And));
                    il.Append(il.Create(OpCodes.Conv_R4));
                    il.Append(il.Create(OpCodes.Ldc_R4, 255.0f));
                    il.Append(il.Create(OpCodes.Div));
                }
                il.Append(il.Create(OpCodes.Newobj, vrefs.ColorCtor4));
                il.Append(il.Create(OpCodes.Stobj, vrefs.ColorType));
            }

            il.Append(il.Create(OpCodes.Ldloc, locArr));
            il.Append(il.Create(OpCodes.Ret));
            body.OptimizeMacros();
            buildRamp.Body = body;
            lvccType.Methods.Add(buildRamp);
        }

        // Exact 6-Channel x 5-Faction HEX/Alpha Matrix (MASTER_TASARIM_PLANI L3128-3135 & ANIMASYON_VE_KINETIK_PLANI L2292-2299)
        static int PackRgba(uint rgb, int alphaPct)
        {
            uint a = (uint)Math.Clamp((int)Math.Round(alphaPct * 255.0 / 100.0), 0, 255);
            return unchecked((int)((rgb << 8) | a));
        }

        int[][] p1Channels =
        [
            [PackRgba(0xFFFCE8, 0),   PackRgba(0xFFFCE8, 85),  PackRgba(0xFFD470, 75), PackRgba(0xE6A832, 30), PackRgba(0x181617, 0)], // colors1: flashSmooth
            [PackRgba(0xFFFCE8, 0),   PackRgba(0xFFFCE8, 90),  PackRgba(0xFFD470, 72), PackRgba(0xB8862D, 32), PackRgba(0x202328, 0)], // colors2: halfcirclesOnGround
            [PackRgba(0xFFFFFF, 0),   PackRgba(0xFFFCE8, 100), PackRgba(0xFFE89E, 80), PackRgba(0xFFD470, 35), PackRgba(0x242120, 0)], // colors3: lightbeams
            [PackRgba(0xFFFCE8, 100), PackRgba(0xFFD470, 90),  PackRgba(0xFFD470, 65), PackRgba(0xC89628, 25), PackRgba(0x202328, 0)], // colors4: linesUpwards + rotationParticle[0]
            [PackRgba(0xFFD470, 0),   PackRgba(0xFFD470, 95),  PackRgba(0xE6A832, 60), PackRgba(0x6E4B16, 25), PackRgba(0x181617, 0)], // colors5: linesWide
            [PackRgba(0xFFFCE8, 0),   PackRgba(0xFFFCE8, 88),  PackRgba(0xFFD470, 75), PackRgba(0x9E6B18, 40), PackRgba(0x202328, 0)], // colors6: runesOnGround
        ];

        int[][] p2Channels =
        [
            [PackRgba(0xFF5C64, 0),   PackRgba(0xFF5C64, 85),  PackRgba(0xFF1A24, 75), PackRgba(0x9E0B14, 30), PackRgba(0x181617, 0)], // colors1: flashSmooth
            [PackRgba(0xFF3B44, 0),   PackRgba(0xFF5258, 90),  PackRgba(0xFF1A24, 72), PackRgba(0x7A0810, 32), PackRgba(0x202328, 0)], // colors2: halfcirclesOnGround
            [PackRgba(0xFF7A80, 0),   PackRgba(0xFF1A24, 100), PackRgba(0xD9111D, 80), PackRgba(0x9E0B14, 35), PackRgba(0x181617, 0)], // colors3: lightbeams
            [PackRgba(0xFF1A24, 100), PackRgba(0xFF1A24, 90),  PackRgba(0xB80D18, 65), PackRgba(0x6E070E, 25), PackRgba(0x202328, 0)], // colors4: linesUpwards + rotationParticle[0]
            [PackRgba(0xFF1A24, 0),   PackRgba(0xFF1A24, 95),  PackRgba(0x9E0B14, 60), PackRgba(0x4A050A, 25), PackRgba(0x181617, 0)], // colors5: linesWide
            [PackRgba(0xFF5C64, 0),   PackRgba(0xFF5258, 88),  PackRgba(0xFF1A24, 75), PackRgba(0x7A0810, 40), PackRgba(0x202328, 0)], // colors6: runesOnGround
        ];

        int[][] p3Channels =
        [
            [PackRgba(0xE2E8F0, 0),   PackRgba(0xE2E8F0, 85),  PackRgba(0xC8D4E3, 75), PackRgba(0x6F7682, 35), PackRgba(0x202328, 0)], // colors1
            [PackRgba(0xC8D4E3, 0),   PackRgba(0xC8D4E3, 90),  PackRgba(0x8F99A8, 72), PackRgba(0x4A5059, 35), PackRgba(0x202328, 0)], // colors2
            [PackRgba(0xF0F4F8, 0),   PackRgba(0xF0F4F8, 100), PackRgba(0xC8D4E3, 80), PackRgba(0x6F7682, 35), PackRgba(0x202328, 0)], // colors3
            [PackRgba(0xC8D4E3, 100), PackRgba(0xC8D4E3, 90),  PackRgba(0x6F7682, 65), PackRgba(0x3B4048, 30), PackRgba(0x202328, 0)], // colors4
            [PackRgba(0xC8D4E3, 0),   PackRgba(0xC8D4E3, 92),  PackRgba(0x6F7682, 60), PackRgba(0x2A2F38, 28), PackRgba(0x181617, 0)], // colors5
            [PackRgba(0xE2E8F0, 0),   PackRgba(0xE2E8F0, 88),  PackRgba(0x9AA4B2, 75), PackRgba(0x4A5059, 40), PackRgba(0x202328, 0)], // colors6
        ];

        int[][] p4Channels =
        [
            [PackRgba(0xFFF0C2, 0),   PackRgba(0xFFF0C2, 85),  PackRgba(0xFFB84D, 75), PackRgba(0xB85D19, 35), PackRgba(0x181617, 0)], // colors1
            [PackRgba(0xFFD470, 0),   PackRgba(0xFFD470, 90),  PackRgba(0xFF9924, 72), PackRgba(0x8F420E, 35), PackRgba(0x202328, 0)], // colors2
            [PackRgba(0xFFF6D6, 0),   PackRgba(0xFFF6D6, 100), PackRgba(0xFFB84D, 80), PackRgba(0x9E4710, 35), PackRgba(0x181617, 0)], // colors3
            [PackRgba(0xFFB84D, 100), PackRgba(0xFFB84D, 90),  PackRgba(0xC46216, 65), PackRgba(0x6E3208, 30), PackRgba(0x202328, 0)], // colors4
            [PackRgba(0xFFB84D, 0),   PackRgba(0xFFB84D, 92),  PackRgba(0x9E4710, 60), PackRgba(0x4A2008, 28), PackRgba(0x181617, 0)], // colors5
            [PackRgba(0xFFE49E, 0),   PackRgba(0xFFE49E, 88),  PackRgba(0xFFB84D, 75), PackRgba(0x8F420E, 40), PackRgba(0x202328, 0)], // colors6
        ];

        int[][] p5Channels =
        [
            [PackRgba(0x9AA1AC, 0),   PackRgba(0x9AA1AC, 85),  PackRgba(0x6F7682, 75), PackRgba(0x2A2F38, 35), PackRgba(0x181617, 0)], // colors1
            [PackRgba(0x6F7682, 0),   PackRgba(0x6F7682, 90),  PackRgba(0x4A5059, 72), PackRgba(0x202328, 35), PackRgba(0x181617, 0)], // colors2
            [PackRgba(0xB0B7C3, 0),   PackRgba(0xB0B7C3, 100), PackRgba(0x6F7682, 80), PackRgba(0x2A2F38, 35), PackRgba(0x181617, 0)], // colors3
            [PackRgba(0x8F99A8, 100), PackRgba(0x8F99A8, 90),  PackRgba(0x4A5059, 65), PackRgba(0x202328, 30), PackRgba(0x181617, 0)], // colors4
            [PackRgba(0x6F7682, 0),   PackRgba(0x6F7682, 92),  PackRgba(0x4A5059, 60), PackRgba(0x181617, 28), PackRgba(0x0D0E11, 0)], // colors5
            [PackRgba(0x9AA1AC, 0),   PackRgba(0x9AA1AC, 88),  PackRgba(0x6F7682, 75), PackRgba(0x202328, 40), PackRgba(0x181617, 0)], // colors6
        ];

        var createForPlayer = new MethodDefinition(
            "createForPlayer",
            MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig,
            lvccType);
        createForPlayer.Parameters.Add(new ParameterDefinition("playerId", ParameterAttributes.None, module.TypeSystem.Int32));

        {
            var body = new MethodBody(createForPlayer) { InitLocals = true };
            var locObj = new VariableDefinition(lvccType);
            body.Variables.Add(locObj);
            var il = body.GetILProcessor();

            il.Append(il.Create(OpCodes.Newobj, lvccCtor));
            il.Append(il.Create(OpCodes.Stloc, locObj));

            FieldDefinition[] colorFields =
            [
                FwwPatches.FindField(lvccType, "colors1"),
                FwwPatches.FindField(lvccType, "colors2"),
                FwwPatches.FindField(lvccType, "colors3"),
                FwwPatches.FindField(lvccType, "colors4"),
                FwwPatches.FindField(lvccType, "colors5"),
                FwwPatches.FindField(lvccType, "colors6"),
            ];

            void EmitAssign6Channels(int[][] chTable)
            {
                for (int c = 0; c < 6; c++)
                {
                    il.Append(il.Create(OpCodes.Ldloc, locObj));
                    for (int k = 0; k < 5; k++)
                        il.Append(il.Create(OpCodes.Ldc_I4, chTable[c][k]));
                    il.Append(il.Create(OpCodes.Call, buildRamp));
                    il.Append(il.Create(OpCodes.Stfld, colorFields[c]));
                }
            }

            var lblP2 = il.Create(OpCodes.Nop);
            var lblP3 = il.Create(OpCodes.Nop);
            var lblP4 = il.Create(OpCodes.Nop);
            var lblP5 = il.Create(OpCodes.Nop);
            var lblDone = il.Create(OpCodes.Nop);

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldc_I4_2));
            il.Append(il.Create(OpCodes.Beq, lblP2));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldc_I4_3));
            il.Append(il.Create(OpCodes.Beq, lblP3));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldc_I4_4));
            il.Append(il.Create(OpCodes.Beq, lblP4));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldc_I4_5));
            il.Append(il.Create(OpCodes.Beq, lblP5));

            // Default / Player 1
            EmitAssign6Channels(p1Channels);
            il.Append(il.Create(OpCodes.Br, lblDone));

            il.Append(lblP2);
            EmitAssign6Channels(p2Channels);
            il.Append(il.Create(OpCodes.Br, lblDone));

            il.Append(lblP3);
            EmitAssign6Channels(p3Channels);
            il.Append(il.Create(OpCodes.Br, lblDone));

            il.Append(lblP4);
            EmitAssign6Channels(p4Channels);
            il.Append(il.Create(OpCodes.Br, lblDone));

            il.Append(lblP5);
            EmitAssign6Channels(p5Channels);

            il.Append(lblDone);
            il.Append(il.Create(OpCodes.Ldloc, locObj));
            il.Append(il.Create(OpCodes.Ret));
            body.OptimizeMacros();
            createForPlayer.Body = body;
            lvccType.Methods.Add(createForPlayer);
        }

        return createForPlayer;
    }

    private static void PatchLinkerVillageCatch(
        ModuleDefinition module,
        EclipseUnity4Refs vrefs,
        MethodDefinition createForPlayer)
    {
        var lvcType = FwwPatches.FindType(module, "LinkerVillageCatch");
        var lvccType = FwwPatches.FindType(module, "LinkerVillageCatchColors");
        var playersField = FwwPatches.FindField(lvcType, "players");
        var playerIdField = FwwPatches.FindField(lvcType, "playerId");
        var setColorMethod = FwwPatches.FindMethod(lvcType, "setColor", p => p.Count == 1 && p[0].ParameterType.Name == "Int32");
        var onEnableMethod = FwwPatches.FindMethod(lvcType, "OnEnable", p => p.Count == 0);

        // Static cached pre-baked StumpRingsP0/P1/P2/P5 shared materials (preserves Dynamic Batching + 0 Material clones + 0 SetColor!)
        var stumpMatsField = new FieldDefinition(
            "eclipseStumpMats",
            FieldAttributes.Private | FieldAttributes.Static,
            new ArrayType(vrefs.MaterialType));
        lvcType.Fields.Add(stumpMatsField);

        var ensureMethod = new MethodDefinition(
            "ensureEclipsePalette",
            MethodAttributes.Private | MethodAttributes.HideBySig,
            module.TypeSystem.Void);

        {
            var body = new MethodBody(ensureMethod) { InitLocals = false };
            var il = body.GetILProcessor();
            var lblPopulate = il.Create(OpCodes.Nop);
            var lblAlloc = il.Create(OpCodes.Nop);

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, playersField));
            il.Append(il.Create(OpCodes.Brfalse, lblAlloc));
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, playersField));
            il.Append(il.Create(OpCodes.Ldlen));
            il.Append(il.Create(OpCodes.Conv_I4));
            il.Append(il.Create(OpCodes.Ldc_I4_5));
            il.Append(il.Create(OpCodes.Bge, lblPopulate));

            il.Append(lblAlloc);
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldc_I4_5));
            il.Append(il.Create(OpCodes.Newarr, lvccType));
            il.Append(il.Create(OpCodes.Stfld, playersField));

            il.Append(lblPopulate);
            for (int slotIdx = 0; slotIdx < 5; slotIdx++)
            {
                int pid = slotIdx + 1;
                il.Append(il.Create(OpCodes.Ldarg_0));
                il.Append(il.Create(OpCodes.Ldfld, playersField));
                il.Append(il.Create(OpCodes.Ldc_I4, slotIdx));
                il.Append(il.Create(OpCodes.Ldc_I4, pid));
                il.Append(il.Create(OpCodes.Call, createForPlayer));
                il.Append(il.Create(OpCodes.Stelem_Ref));
            }
            il.Append(il.Create(OpCodes.Ret));
            body.OptimizeMacros();
            ensureMethod.Body = body;
            lvcType.Methods.Add(ensureMethod);
        }

        // updateEclipseStumpRings(int pid): attaches/updates "EclipseStumpRings" child Circle (localPos=(0,0.08,0), scale=(4.2,1,4.2))
        var updateStumpMethod = new MethodDefinition(
            "updateEclipseStumpRings",
            MethodAttributes.Private | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        updateStumpMethod.Parameters.Add(new ParameterDefinition("pid", ParameterAttributes.None, module.TypeSystem.Int32));

        {
            var body = new MethodBody(updateStumpMethod) { InitLocals = true };
            var locSelfTr = new VariableDefinition(vrefs.TransformType);
            var locRingTr = new VariableDefinition(vrefs.TransformType);
            var locPrefab = new VariableDefinition(vrefs.GameObjectType);
            var locGo = new VariableDefinition(vrefs.GameObjectType);
            var locMr = new VariableDefinition(vrefs.MeshRendererType);
            var locSlot = new VariableDefinition(module.TypeSystem.Int32);
            var locPath = new VariableDefinition(module.TypeSystem.String);
            var locMat = new VariableDefinition(vrefs.MaterialType);
            body.Variables.Add(locSelfTr);
            body.Variables.Add(locRingTr);
            body.Variables.Add(locPrefab);
            body.Variables.Add(locGo);
            body.Variables.Add(locMr);
            body.Variables.Add(locSlot);
            body.Variables.Add(locPath);
            body.Variables.Add(locMat);

            var il = body.GetILProcessor();
            var lblHaveRing = il.Create(OpCodes.Nop);
            var lblRet = il.Create(OpCodes.Ret);
            var lblHaveArr = il.Create(OpCodes.Nop);
            var lblHaveMat = il.Create(OpCodes.Nop);
            var lblCheckP1 = il.Create(OpCodes.Nop);
            var lblCheckP2 = il.Create(OpCodes.Nop);
            var lblPathP5 = il.Create(OpCodes.Nop);
            var lblLoadMat = il.Create(OpCodes.Nop);

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Call, vrefs.ComponentGetTransform));
            il.Append(il.Create(OpCodes.Stloc, locSelfTr));
            il.Append(il.Create(OpCodes.Ldloc, locSelfTr));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldloc, locSelfTr));
            il.Append(il.Create(OpCodes.Ldstr, "EclipseStumpRings"));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformFind));
            il.Append(il.Create(OpCodes.Stloc, locRingTr));
            il.Append(il.Create(OpCodes.Ldloc, locRingTr));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brtrue, lblHaveRing));

            // Instantiate Prefabs/Fillings/Circle
            il.Append(il.Create(OpCodes.Ldstr, "Prefabs/Fillings/Circle"));
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locPrefab));
            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectInstantiate1));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locGo));
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldstr, "EclipseStumpRings"));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.UnityObjectSetName));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetTransform));
            il.Append(il.Create(OpCodes.Stloc, locRingTr));

            il.Append(il.Create(OpCodes.Ldloc, locRingTr));
            il.Append(il.Create(OpCodes.Ldloc, locSelfTr));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetParent));

            il.Append(il.Create(OpCodes.Ldloc, locRingTr));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 0.0f, 0.08f, 0.0f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalPosition));

            il.Append(il.Create(OpCodes.Ldloc, locRingTr));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 0.0f, 0.0f, 0.0f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalEulerAngles));

            il.Append(il.Create(OpCodes.Ldloc, locRingTr));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 4.2f, 1.0f, 4.2f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));

            il.Append(lblHaveRing);
            il.Append(il.Create(OpCodes.Ldloc, locRingTr));
            il.Append(il.Create(OpCodes.Ldtoken, vrefs.MeshRendererType));
            il.Append(il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetComponentByType));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MeshRendererType));
            il.Append(il.Create(OpCodes.Stloc, locMr));
            il.Append(il.Create(OpCodes.Ldloc, locMr));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            // slot = Mathf.Clamp(pid, 0, 5)
            il.Append(il.Create(OpCodes.Ldarg_1));
            il.Append(il.Create(OpCodes.Ldc_I4_0));
            il.Append(il.Create(OpCodes.Ldc_I4_5));
            il.Append(il.Create(OpCodes.Call, vrefs.MathfClampInt));
            il.Append(il.Create(OpCodes.Stloc, locSlot));

            // Ensure eclipseStumpMats[6] exists
            il.Append(il.Create(OpCodes.Ldsfld, stumpMatsField));
            il.Append(il.Create(OpCodes.Brtrue, lblHaveArr));
            il.Append(il.Create(OpCodes.Ldc_I4_6));
            il.Append(il.Create(OpCodes.Newarr, vrefs.MaterialType));
            il.Append(il.Create(OpCodes.Stsfld, stumpMatsField));

            il.Append(lblHaveArr);
            il.Append(il.Create(OpCodes.Ldsfld, stumpMatsField));
            il.Append(il.Create(OpCodes.Ldloc, locSlot));
            il.Append(il.Create(OpCodes.Ldelem_Ref));
            il.Append(il.Create(OpCodes.Stloc, locMat));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brtrue, lblHaveMat));

            // Directly load pre-baked static ResourceManager StumpRings material (0 Material clones, 0 SetColor):
            //   slot == 0 -> Materials/Buildings/StumpRingsP0 (cold ash age ring)
            //   slot == 1 -> Materials/Buildings/StumpRingsP1 (white-gold)
            //   slot == 2 -> Materials/Buildings/StumpRingsP2 (crimson magma)
            //   slot >= 3 -> Materials/Buildings/StumpRingsP5 (silver-ash corona)
            il.Append(il.Create(OpCodes.Ldloc, locSlot));
            il.Append(il.Create(OpCodes.Brtrue, lblCheckP1));
            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/StumpRingsP0"));
            il.Append(il.Create(OpCodes.Stloc, locPath));
            il.Append(il.Create(OpCodes.Br, lblLoadMat));

            il.Append(lblCheckP1);
            il.Append(il.Create(OpCodes.Ldloc, locSlot));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Bne_Un, lblCheckP2));
            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/StumpRingsP1"));
            il.Append(il.Create(OpCodes.Stloc, locPath));
            il.Append(il.Create(OpCodes.Br, lblLoadMat));

            il.Append(lblCheckP2);
            il.Append(il.Create(OpCodes.Ldloc, locSlot));
            il.Append(il.Create(OpCodes.Ldc_I4_2));
            il.Append(il.Create(OpCodes.Bne_Un, lblPathP5));
            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/StumpRingsP2"));
            il.Append(il.Create(OpCodes.Stloc, locPath));
            il.Append(il.Create(OpCodes.Br, lblLoadMat));

            il.Append(lblPathP5);
            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/StumpRingsP5"));
            il.Append(il.Create(OpCodes.Stloc, locPath));

            il.Append(lblLoadMat);
            il.Append(il.Create(OpCodes.Ldloc, locPath));
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MaterialType));
            il.Append(il.Create(OpCodes.Stloc, locMat));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldsfld, stumpMatsField));
            il.Append(il.Create(OpCodes.Ldloc, locSlot));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Stelem_Ref));

            il.Append(lblHaveMat);
            il.Append(il.Create(OpCodes.Ldloc, locMr));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.RendererSetSharedMaterial));

            il.Append(lblRet);
            body.OptimizeMacros();
            updateStumpMethod.Body = body;
            lvcType.Methods.Add(updateStumpMethod);
        }

        // OnEnable: ensure palette, update stump rings for this.playerId, and if playerId != 0 call setColor(this.playerId)
        {
            var body = new MethodBody(onEnableMethod) { InitLocals = false };
            var il = body.GetILProcessor();
            var lblRet = il.Create(OpCodes.Ret);

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Call, ensureMethod));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, playerIdField));
            il.Append(il.Create(OpCodes.Call, updateStumpMethod));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, playerIdField));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, playerIdField));
            il.Append(il.Create(OpCodes.Callvirt, setColorMethod));
            il.Append(lblRet);

            body.OptimizeMacros();
            onEnableMethod.Body = body;
        }

        EditBody(setColorMethod, (body, il) =>
        {
            var first = body.Instructions[0];
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Call, ensureMethod));
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_1));
            il.InsertBefore(first, il.Create(OpCodes.Call, updateStumpMethod));
        });
    }

    // =========================================================================
    // 4. Units & 21 Towers Tier Material Routing + 3D Podium Sync
    // =========================================================================

    private static MethodDefinition AddMaterialChangerChangeUnitBump(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var mcType = FwwPatches.FindType(module, "MaterialChanger");
        var mcItemsField = FwwPatches.FindField(mcType, "items");
        var matChangeType = FwwPatches.FindType(module, "MaterialChange");
        var setMaterialMethod = FwwPatches.FindMethod(matChangeType, "setMaterial", p => p.Count == 1);
        var getMatUnitBump = FwwPatches.FindMethod(module, "Players", "getMaterialUnit", p => p.Count == 2);
        var getMatUnitPlain = FwwPatches.FindMethod(module, "Players", "getMaterialUnit", p => p.Count == 1);

        var method = new MethodDefinition(
            "changeUnit",
            MethodAttributes.Public | MethodAttributes.Virtual | MethodAttributes.NewSlot | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        method.Parameters.Add(new ParameterDefinition("playerId", ParameterAttributes.None, module.TypeSystem.Int32));
        method.Parameters.Add(new ParameterDefinition("bump", ParameterAttributes.None, module.TypeSystem.Boolean));

        var body = new MethodBody(method) { InitLocals = true };
        var locMat = new VariableDefinition(vrefs.MaterialType);
        var locIdx = new VariableDefinition(module.TypeSystem.Int32);
        var locArr = new VariableDefinition(new ArrayType(matChangeType));
        var locLen = new VariableDefinition(module.TypeSystem.Int32);
        body.Variables.Add(locMat);
        body.Variables.Add(locIdx);
        body.Variables.Add(locArr);
        body.Variables.Add(locLen);

        var il = body.GetILProcessor();
        var lblRet = il.Create(OpCodes.Ret);
        var lblHaveMat = il.Create(OpCodes.Nop);
        var lblLoopCond = il.Create(OpCodes.Nop);
        var lblLoopBody = il.Create(OpCodes.Nop);

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, mcItemsField));
        il.Append(il.Create(OpCodes.Brfalse, lblRet));

        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldarg_2));
        il.Append(il.Create(OpCodes.Call, getMatUnitBump));
        il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
        il.Append(il.Create(OpCodes.Isinst, vrefs.MaterialType));
        il.Append(il.Create(OpCodes.Stloc, locMat));

        il.Append(il.Create(OpCodes.Ldloc, locMat));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brtrue, lblHaveMat));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Call, getMatUnitPlain));
        il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
        il.Append(il.Create(OpCodes.Isinst, vrefs.MaterialType));
        il.Append(il.Create(OpCodes.Stloc, locMat));

        il.Append(lblHaveMat);
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Stloc, locIdx));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, mcItemsField));
        il.Append(il.Create(OpCodes.Stloc, locArr));
        il.Append(il.Create(OpCodes.Ldloc, locArr));
        il.Append(il.Create(OpCodes.Ldlen));
        il.Append(il.Create(OpCodes.Conv_I4));
        il.Append(il.Create(OpCodes.Stloc, locLen));
        il.Append(il.Create(OpCodes.Br, lblLoopCond));

        il.Append(lblLoopBody);
        il.Append(il.Create(OpCodes.Ldloc, locArr));
        il.Append(il.Create(OpCodes.Ldloc, locIdx));
        il.Append(il.Create(OpCodes.Ldelem_Ref));
        il.Append(il.Create(OpCodes.Ldloc, locMat));
        il.Append(il.Create(OpCodes.Callvirt, setMaterialMethod));
        il.Append(il.Create(OpCodes.Ldloc, locIdx));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Add));
        il.Append(il.Create(OpCodes.Stloc, locIdx));

        il.Append(lblLoopCond);
        il.Append(il.Create(OpCodes.Ldloc, locIdx));
        il.Append(il.Create(OpCodes.Ldloc, locLen));
        il.Append(il.Create(OpCodes.Blt, lblLoopBody));

        il.Append(lblRet);
        body.OptimizeMacros();
        method.Body = body;
        mcType.Methods.Add(method);
        return method;
    }

    private static MethodDefinition AddPlayersGetEclipseUnitMaterialPath(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var playersType = FwwPatches.FindType(module, "Players");
        var method = new MethodDefinition(
            "getEclipseUnitMaterialPath",
            MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig,
            module.TypeSystem.String);
        method.Parameters.Add(new ParameterDefinition("playerId", ParameterAttributes.None, module.TypeSystem.Int32));
        method.Parameters.Add(new ParameterDefinition("branch", ParameterAttributes.None, module.TypeSystem.Int32));
        method.Parameters.Add(new ParameterDefinition("level", ParameterAttributes.None, module.TypeSystem.Int32));
        method.Parameters.Add(new ParameterDefinition("isWorker", ParameterAttributes.None, module.TypeSystem.Boolean));

        var body = new MethodBody(method) { InitLocals = true };
        var locPrefix = new VariableDefinition(module.TypeSystem.String);
        body.Variables.Add(locPrefix);
        var il = body.GetILProcessor();

        var lblNotP5 = il.Create(OpCodes.Nop);
        var lblP1OrP2 = il.Create(OpCodes.Nop);
        var lblP1Prefix = il.Create(OpCodes.Nop);
        var lblHavePrefix = il.Create(OpCodes.Nop);
        var lblReturnBase = il.Create(OpCodes.Nop);
        var lblCheckSummonOrT2 = il.Create(OpCodes.Nop);
        var lblReturnR0 = il.Create(OpCodes.Nop);
        var lblCheckR1 = il.Create(OpCodes.Nop);
        var lblReturnR1 = il.Create(OpCodes.Nop);
        var lblReturnR2 = il.Create(OpCodes.Nop);

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_5));
        il.Append(il.Create(OpCodes.Bne_Un, lblNotP5));
        il.Append(il.Create(OpCodes.Ldstr, "Materials/Units/Player5"));
        il.Append(il.Create(OpCodes.Ret));

        il.Append(lblNotP5);
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Beq, lblP1OrP2));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_2));
        il.Append(il.Create(OpCodes.Beq, lblP1OrP2));
        il.Append(il.Create(OpCodes.Ldstr, "Materials/Units/QuenchAsh"));
        il.Append(il.Create(OpCodes.Ret));

        il.Append(lblP1OrP2);
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_2));
        il.Append(il.Create(OpCodes.Bne_Un, lblP1Prefix));
        il.Append(il.Create(OpCodes.Ldstr, "Materials/Units/Player2"));
        il.Append(il.Create(OpCodes.Stloc, locPrefix));
        il.Append(il.Create(OpCodes.Br, lblHavePrefix));

        il.Append(lblP1Prefix);
        il.Append(il.Create(OpCodes.Ldstr, "Materials/Units/Player1"));
        il.Append(il.Create(OpCodes.Stloc, locPrefix));

        il.Append(lblHavePrefix);
        il.Append(il.Create(OpCodes.Ldarg_3));
        il.Append(il.Create(OpCodes.Brtrue, lblReturnBase));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldc_I4, 20));
        il.Append(il.Create(OpCodes.Beq, lblReturnBase));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldc_I4, 18));
        il.Append(il.Create(OpCodes.Bge, lblCheckSummonOrT2));
        il.Append(il.Create(OpCodes.Ldarg_2));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Ble, lblReturnBase));

        il.Append(lblCheckSummonOrT2);
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldc_I4, 18));
        il.Append(il.Create(OpCodes.Bge, lblReturnR0));
        il.Append(il.Create(OpCodes.Ldarg_2));
        il.Append(il.Create(OpCodes.Ldc_I4_3));
        il.Append(il.Create(OpCodes.Beq, lblReturnR0));
        il.Append(il.Create(OpCodes.Br, lblCheckR1));

        il.Append(lblReturnR0);
        il.Append(il.Create(OpCodes.Ldloc, locPrefix));
        il.Append(il.Create(OpCodes.Ldstr, "_R0"));
        il.Append(il.Create(OpCodes.Call, vrefs.StringConcat2));
        il.Append(il.Create(OpCodes.Ret));

        il.Append(lblCheckR1);
        il.Append(il.Create(OpCodes.Ldarg_2));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Beq, lblReturnR1));
        il.Append(il.Create(OpCodes.Ldarg_2));
        il.Append(il.Create(OpCodes.Ldc_I4_4));
        il.Append(il.Create(OpCodes.Beq, lblReturnR1));
        il.Append(il.Create(OpCodes.Br, lblReturnR2));

        il.Append(lblReturnR1);
        il.Append(il.Create(OpCodes.Ldloc, locPrefix));
        il.Append(il.Create(OpCodes.Ldstr, "_R1"));
        il.Append(il.Create(OpCodes.Call, vrefs.StringConcat2));
        il.Append(il.Create(OpCodes.Ret));

        il.Append(lblReturnR2);
        il.Append(il.Create(OpCodes.Ldloc, locPrefix));
        il.Append(il.Create(OpCodes.Ldstr, "_R2"));
        il.Append(il.Create(OpCodes.Call, vrefs.StringConcat2));
        il.Append(il.Create(OpCodes.Ret));

        il.Append(lblReturnBase);
        il.Append(il.Create(OpCodes.Ldloc, locPrefix));
        il.Append(il.Create(OpCodes.Ret));

        body.OptimizeMacros();
        method.Body = body;
        playersType.Methods.Add(method);
        return method;
    }

    private static MethodDefinition AddMaterialChangerChangeUnitByPath(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var mcType = FwwPatches.FindType(module, "MaterialChanger");
        var mcItemsField = FwwPatches.FindField(mcType, "items");
        var matChangeType = FwwPatches.FindType(module, "MaterialChange");
        var setMaterialMethod = FwwPatches.FindMethod(matChangeType, "setMaterial", p => p.Count == 1);
        var getMatUnitPlain = FwwPatches.FindMethod(module, "Players", "getMaterialUnit", p => p.Count == 1);

        var method = new MethodDefinition(
            "changeUnitByPath",
            MethodAttributes.Public | MethodAttributes.Virtual | MethodAttributes.NewSlot | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        method.Parameters.Add(new ParameterDefinition("matPath", ParameterAttributes.None, module.TypeSystem.String));
        method.Parameters.Add(new ParameterDefinition("fallbackPlayerId", ParameterAttributes.None, module.TypeSystem.Int32));

        var body = new MethodBody(method) { InitLocals = true };
        var locMat = new VariableDefinition(vrefs.MaterialType);
        var locIdx = new VariableDefinition(module.TypeSystem.Int32);
        var locArr = new VariableDefinition(new ArrayType(matChangeType));
        var locLen = new VariableDefinition(module.TypeSystem.Int32);
        body.Variables.Add(locMat);
        body.Variables.Add(locIdx);
        body.Variables.Add(locArr);
        body.Variables.Add(locLen);

        var il = body.GetILProcessor();
        var lblRet = il.Create(OpCodes.Ret);
        var lblHaveMat = il.Create(OpCodes.Nop);
        var lblLoopCond = il.Create(OpCodes.Nop);
        var lblLoopBody = il.Create(OpCodes.Nop);

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, mcItemsField));
        il.Append(il.Create(OpCodes.Brfalse, lblRet));

        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
        il.Append(il.Create(OpCodes.Isinst, vrefs.MaterialType));
        il.Append(il.Create(OpCodes.Stloc, locMat));

        il.Append(il.Create(OpCodes.Ldloc, locMat));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brtrue, lblHaveMat));

        il.Append(il.Create(OpCodes.Ldarg_2));
        il.Append(il.Create(OpCodes.Call, getMatUnitPlain));
        il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
        il.Append(il.Create(OpCodes.Isinst, vrefs.MaterialType));
        il.Append(il.Create(OpCodes.Stloc, locMat));

        il.Append(lblHaveMat);
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Stloc, locIdx));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, mcItemsField));
        il.Append(il.Create(OpCodes.Stloc, locArr));
        il.Append(il.Create(OpCodes.Ldloc, locArr));
        il.Append(il.Create(OpCodes.Ldlen));
        il.Append(il.Create(OpCodes.Conv_I4));
        il.Append(il.Create(OpCodes.Stloc, locLen));
        il.Append(il.Create(OpCodes.Br, lblLoopCond));

        il.Append(lblLoopBody);
        il.Append(il.Create(OpCodes.Ldloc, locArr));
        il.Append(il.Create(OpCodes.Ldloc, locIdx));
        il.Append(il.Create(OpCodes.Ldelem_Ref));
        il.Append(il.Create(OpCodes.Ldloc, locMat));
        il.Append(il.Create(OpCodes.Callvirt, setMaterialMethod));
        il.Append(il.Create(OpCodes.Ldloc, locIdx));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Add));
        il.Append(il.Create(OpCodes.Stloc, locIdx));

        il.Append(lblLoopCond);
        il.Append(il.Create(OpCodes.Ldloc, locIdx));
        il.Append(il.Create(OpCodes.Ldloc, locLen));
        il.Append(il.Create(OpCodes.Blt, lblLoopBody));

        il.Append(lblRet);
        body.OptimizeMacros();
        method.Body = body;
        mcType.Methods.Add(method);
        return method;
    }

    private static void PatchUnitMainSetupMaterialBump(
        ModuleDefinition module,
        EclipseUnity4Refs vrefs,
        MethodDefinition getUnitMatPath,
        MethodDefinition changeUnitByPath)
    {
        var umType = FwwPatches.FindType(module, "UnitMain");
        var buType = FwwPatches.FindType(module, "BuildingUnit");
        var setupMatBump = FwwPatches.FindMethod(
            umType,
            "setupMaterial",
            p => p.Count == 2 && p[0].ParameterType.Name == "Int32" && p[1].ParameterType.Name == "Boolean");
        var setupAutoField = FwwPatches.FindField(umType, "setupMaterialsAuto");
        var matChangerField = FwwPatches.FindField(umType, "materialChanger");
        var unitField = FwwPatches.FindField(umType, "unit");
        var workerField = FwwPatches.FindField(umType, "worker");
        var branchField = FwwPatches.FindField(buType, "branch");
        var levelField = FwwPatches.FindField(buType, "level");

        var body = new MethodBody(setupMatBump) { InitLocals = true };
        var locBranch = new VariableDefinition(module.TypeSystem.Int32);
        var locLevel = new VariableDefinition(module.TypeSystem.Int32);
        var locPath = new VariableDefinition(module.TypeSystem.String);
        body.Variables.Add(locBranch);
        body.Variables.Add(locLevel);
        body.Variables.Add(locPath);

        var il = body.GetILProcessor();
        var lblRet = il.Create(OpCodes.Ret);
        var lblAfterUnit = il.Create(OpCodes.Nop);

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, setupAutoField));
        il.Append(il.Create(OpCodes.Brfalse, lblRet));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, matChangerField));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, lblRet));

        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Stloc, locBranch));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Stloc, locLevel));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, unitField));
        il.Append(il.Create(OpCodes.Brfalse, lblAfterUnit));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, unitField));
        il.Append(il.Create(OpCodes.Ldfld, branchField));
        il.Append(il.Create(OpCodes.Stloc, locBranch));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, unitField));
        il.Append(il.Create(OpCodes.Ldfld, levelField));
        il.Append(il.Create(OpCodes.Stloc, locLevel));

        il.Append(lblAfterUnit);
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldloc, locBranch));
        il.Append(il.Create(OpCodes.Ldloc, locLevel));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, workerField));
        il.Append(il.Create(OpCodes.Call, getUnitMatPath));
        il.Append(il.Create(OpCodes.Stloc, locPath));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, matChangerField));
        il.Append(il.Create(OpCodes.Ldloc, locPath));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Callvirt, changeUnitByPath));

        il.Append(lblRet);
        body.OptimizeMacros();
        setupMatBump.Body = body;
    }

    private static MethodDefinition AddBuildingMainTowerMaterialHelpers(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var bmType = FwwPatches.FindType(module, "BuildingMain");
        var bmPlayerId = FwwPatches.FindField(bmType, "playerId");
        var bmTowerLevel = FwwPatches.FindField(bmType, "towerLevel");

        // Static helper: BuildingMain.applyTowerMaterialToObject(GameObject root, int playerId, int level)
        var applyToObj = new MethodDefinition(
            "applyTowerMaterialToObject",
            MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        applyToObj.Parameters.Add(new ParameterDefinition("root", ParameterAttributes.None, vrefs.GameObjectType));
        applyToObj.Parameters.Add(new ParameterDefinition("playerId", ParameterAttributes.None, module.TypeSystem.Int32));
        applyToObj.Parameters.Add(new ParameterDefinition("level", ParameterAttributes.None, module.TypeSystem.Int32));

        {
            var body = new MethodBody(applyToObj) { InitLocals = true };
            var locClamped = new VariableDefinition(module.TypeSystem.Int32);
            var locPath = new VariableDefinition(module.TypeSystem.String);
            var locMat = new VariableDefinition(vrefs.MaterialType);
            var locComps = new VariableDefinition(new ArrayType(vrefs.ComponentType));
            var locIdx = new VariableDefinition(module.TypeSystem.Int32);
            var locLen = new VariableDefinition(module.TypeSystem.Int32);
            var locMr = new VariableDefinition(vrefs.MeshRendererType);
            var locShared = new VariableDefinition(vrefs.MaterialType);
            body.Variables.Add(locClamped);
            body.Variables.Add(locPath);
            body.Variables.Add(locMat);
            body.Variables.Add(locComps);
            body.Variables.Add(locIdx);
            body.Variables.Add(locLen);
            body.Variables.Add(locMr);
            body.Variables.Add(locShared);

            var il = body.GetILProcessor();
            var lblRet = il.Create(OpCodes.Ret);
            var lblP1 = il.Create(OpCodes.Nop);
            var lblConcat = il.Create(OpCodes.Nop);
            var lblLoopCond = il.Create(OpCodes.Nop);
            var lblLoopBody = il.Create(OpCodes.Nop);
            var lblNext = il.Create(OpCodes.Nop);

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldarg_2));
            il.Append(il.Create(OpCodes.Ldc_I4_0));
            il.Append(il.Create(OpCodes.Ldc_I4_4));
            il.Append(il.Create(OpCodes.Call, vrefs.MathfClampInt));
            il.Append(il.Create(OpCodes.Stloc, locClamped));

            il.Append(il.Create(OpCodes.Ldarg_1));
            il.Append(il.Create(OpCodes.Ldc_I4_2));
            il.Append(il.Create(OpCodes.Bne_Un, lblP1));
            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/TurretP2_L"));
            il.Append(il.Create(OpCodes.Br, lblConcat));
            il.Append(lblP1);
            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/TurretP1_L"));

            il.Append(lblConcat);
            il.Append(il.Create(OpCodes.Ldloca_S, locClamped));
            il.Append(il.Create(OpCodes.Call, vrefs.Int32ToString));
            il.Append(il.Create(OpCodes.Call, vrefs.StringConcat2));
            il.Append(il.Create(OpCodes.Stloc, locPath));

            il.Append(il.Create(OpCodes.Ldloc, locPath));
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MaterialType));
            il.Append(il.Create(OpCodes.Stloc, locMat));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldtoken, vrefs.MeshRendererType));
            il.Append(il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetComponentsInChildren2));
            il.Append(il.Create(OpCodes.Stloc, locComps));
            il.Append(il.Create(OpCodes.Ldloc, locComps));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldc_I4_0));
            il.Append(il.Create(OpCodes.Stloc, locIdx));
            il.Append(il.Create(OpCodes.Ldloc, locComps));
            il.Append(il.Create(OpCodes.Ldlen));
            il.Append(il.Create(OpCodes.Conv_I4));
            il.Append(il.Create(OpCodes.Stloc, locLen));
            il.Append(il.Create(OpCodes.Br, lblLoopCond));

            il.Append(lblLoopBody);
            il.Append(il.Create(OpCodes.Ldloc, locComps));
            il.Append(il.Create(OpCodes.Ldloc, locIdx));
            il.Append(il.Create(OpCodes.Ldelem_Ref));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MeshRendererType));
            il.Append(il.Create(OpCodes.Stloc, locMr));
            il.Append(il.Create(OpCodes.Ldloc, locMr));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblNext));

            il.Append(il.Create(OpCodes.Ldloc, locMr));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.RendererGetSharedMaterial));
            il.Append(il.Create(OpCodes.Stloc, locShared));
            il.Append(il.Create(OpCodes.Ldloc, locShared));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblNext));

            il.Append(il.Create(OpCodes.Ldloc, locShared));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.UnityObjectGetName));
            il.Append(il.Create(OpCodes.Ldstr, "PlayerTurrets"));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.StringStartsWith1));
            il.Append(il.Create(OpCodes.Brfalse, lblNext));

            il.Append(il.Create(OpCodes.Ldloc, locMr));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.RendererSetSharedMaterial));

            il.Append(lblNext);
            il.Append(il.Create(OpCodes.Ldloc, locIdx));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Add));
            il.Append(il.Create(OpCodes.Stloc, locIdx));

            il.Append(lblLoopCond);
            il.Append(il.Create(OpCodes.Ldloc, locIdx));
            il.Append(il.Create(OpCodes.Ldloc, locLen));
            il.Append(il.Create(OpCodes.Blt, lblLoopBody));

            il.Append(lblRet);
            body.OptimizeMacros();
            applyToObj.Body = body;
            bmType.Methods.Add(applyToObj);
        }

        // Instance method: BuildingMain.applyEclipseTowerMaterial()
        var applyTowerMat = new MethodDefinition(
            "applyEclipseTowerMaterial",
            MethodAttributes.Public | MethodAttributes.Virtual | MethodAttributes.NewSlot | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        {
            var body = new MethodBody(applyTowerMat) { InitLocals = false };
            var il = body.GetILProcessor();
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Call, vrefs.ComponentGetGameObject));
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, bmPlayerId));
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, bmTowerLevel));
            il.Append(il.Create(OpCodes.Call, applyToObj));
            il.Append(il.Create(OpCodes.Ret));
            body.OptimizeMacros();
            applyTowerMat.Body = body;
            bmType.Methods.Add(applyTowerMat);
        }

        return applyToObj;
    }

    private static void PatchUpgradesPlatformUnitCreateUnit(
        ModuleDefinition module,
        EclipseUnity4Refs vrefs,
        MethodDefinition applyTowerMatToObj)
    {
        var upuType = FwwPatches.FindType(module, "UpgradesPlatformUnit");
        var umType = FwwPatches.FindType(module, "UnitMain");
        var udbiType = FwwPatches.FindType(module, "UnitDataBranchItem");
        var tiType = FwwPatches.FindType(module, "TurretInfo");
        var createUnit = FwwPatches.FindMethod(upuType, "createUnit", p => p.Count == 0);
        var typeField = FwwPatches.FindField(upuType, "type");
        var itemField = FwwPatches.FindField(upuType, "item");
        var objField = FwwPatches.FindField(upuType, "obj");
        var unitField = FwwPatches.FindField(umType, "unit");
        var tiLevelField = FwwPatches.FindField(tiType, "level");
        var getUnitData = FwwPatches.FindMethod(udbiType, "getUnitData", p => p.Count == 0);
        var getTowerData = FwwPatches.FindMethod(udbiType, "getTowerData", p => p.Count == 0);

        EditBody(createUnit, (body, il) =>
        {
            // A. Faz 3 Unit 3D podium sync
            var setupCall = body.Instructions.FirstOrDefault(
                ins => (ins.OpCode == OpCodes.Call || ins.OpCode == OpCodes.Callvirt)
                    && ins.Operand is MethodReference mr && mr.Name == "setupMaterial" && mr.Parameters.Count == 2)
                ?? throw new InvalidOperationException("UpgradesPlatformUnit.createUnit: setupMaterial(1, true) call not found");

            var ldUm = setupCall.Previous!.Previous!.Previous!;
            if (ldUm.OpCode != OpCodes.Ldloc)
                throw new InvalidOperationException($"UpgradesPlatformUnit.createUnit: expected Ldloc for unitMain, got {ldUm.OpCode}");
            var varUm = (VariableDefinition)ldUm.Operand;

            var lblSkipUnit = il.Create(OpCodes.Nop);
            var seqUnit = new Instruction[]
            {
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, typeField),
                il.Create(OpCodes.Brtrue, lblSkipUnit), // UnitDataBranchType.Unit == 0
                il.Create(OpCodes.Ldloc, varUm),
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, itemField),
                il.Create(OpCodes.Callvirt, getUnitData),
                il.Create(OpCodes.Stfld, unitField),
                lblSkipUnit,
            };
            foreach (var ins in seqUnit)
                il.InsertBefore(ldUm, ins);

            // B. Faz 4 Tower 3D podium sync: if (type == UnitDataBranchType.Tower && item != null && obj != null)
            var updateStatesCall = body.Instructions.FirstOrDefault(
                ins => (ins.OpCode == OpCodes.Call || ins.OpCode == OpCodes.Callvirt)
                    && ins.Operand is MethodReference mr && mr.Name == "updateStates")
                ?? throw new InvalidOperationException("UpgradesPlatformUnit.createUnit: updateStates() call not found");
            var anchor = updateStatesCall.Previous!; // ldarg.0 before callvirt updateStates

            var locTd = new VariableDefinition(tiType);
            body.Variables.Add(locTd);

            var lblSkipTower = il.Create(OpCodes.Nop);
            var seqTower = new Instruction[]
            {
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, typeField),
                il.Create(OpCodes.Ldc_I4_1), // UnitDataBranchType.Tower == 1
                il.Create(OpCodes.Bne_Un, lblSkipTower),
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, itemField),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brfalse, lblSkipTower),
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, itemField),
                il.Create(OpCodes.Callvirt, getTowerData),
                il.Create(OpCodes.Stloc, locTd),
                il.Create(OpCodes.Ldloc, locTd),
                il.Create(OpCodes.Brfalse, lblSkipTower),
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, objField),
                il.Create(OpCodes.Ldc_I4_1),
                il.Create(OpCodes.Ldloc, locTd),
                il.Create(OpCodes.Ldfld, tiLevelField),
                il.Create(OpCodes.Call, applyTowerMatToObj),
                lblSkipTower,
            };
            foreach (var ins in seqTower)
                il.InsertBefore(anchor, ins);
        });
    }

    private static void PatchItemWindowUpdateLight(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var method = FwwPatches.FindMethod(module, "ItemWindow", "updateLight", p => p.Count == 0);
        EditBody(method, (body, il) =>
        {
            void ReplaceColorGetter(string getterName, float r, float g, float b, float a)
            {
                var target = body.Instructions.FirstOrDefault(
                    ins => ins.OpCode == OpCodes.Call && ins.Operand is MethodReference mr && mr.Name == getterName && mr.DeclaringType.Name == "Color")
                    ?? throw new InvalidOperationException($"ItemWindow.updateLight: Color.{getterName} not found");
                var seq = EmitNewColor(il, vrefs.ColorCtor4, r, g, b, a);
                il.Replace(target, seq[0]);
                var cur = seq[0];
                for (int i = 1; i < seq.Length; i++)
                {
                    il.InsertAfter(cur, seq[i]);
                    cur = seq[i];
                }
            }

            ReplaceColorGetter("get_red", 1.0f, 0.1019608f, 0.1411765f, 0.94f);
            ReplaceColorGetter("get_green", 1.0f, 0.8313726f, 0.4392157f, 0.96f);
            ReplaceColorGetter("get_white", 0.1254902f, 0.1372549f, 0.1568628f, 0.0f);
        });
    }

    private static void PatchGateButtonLockBuild(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var gbType = FwwPatches.FindType(module, "GateButton");
        var buildLockField = FwwPatches.FindField(gbType, "buildLock");
        var method = FwwPatches.FindMethod(gbType, "lockBuild", p => p.Count == 0);

        EditBody(method, (body, il) =>
        {
            var setActiveCall = body.Instructions.FirstOrDefault(
                ins => (ins.OpCode == OpCodes.Call || ins.OpCode == OpCodes.Callvirt)
                    && ins.Operand is MethodReference mr && mr.Name == "SetActive")
                ?? throw new InvalidOperationException("GateButton.lockBuild: GameObject.SetActive call not found");

            var after = new List<Instruction>
            {
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, buildLockField),
                il.Create(OpCodes.Ldc_R4, 0.18f),
            };
            after.AddRange(EmitNewColor(il, vrefs.ColorCtor4, 1.0f, 0.8313726f, 0.4392157f, 1.0f));
            after.Add(il.Create(OpCodes.Call, vrefs.TweenColorBegin));
            after.Add(il.Create(OpCodes.Pop));

            var cur = setActiveCall;
            foreach (var ins in after)
            {
                il.InsertAfter(cur, ins);
                cur = ins;
            }
        });
    }

    // =========================================================================
    // 6. Faz 2 KİLİT-5 UI Kinetic Patches
    // =========================================================================

    private static void PatchLinkerCastleIconSetText(
        ModuleDefinition module,
        EclipseUnity4Refs vrefs,
        MethodDefinition getEclipseColor)
    {
        var lciType = FwwPatches.FindType(module, "LinkerCastleIcon");
        var setText = FwwPatches.FindMethod(lciType, "setText", p => p.Count == 1 && p[0].ParameterType.Name == "Int32");
        var uiLabelField = FwwPatches.FindField(lciType, "uiLabel");
        var uiPointField = FwwPatches.FindField(lciType, "uiPoint");
        var playerIdField = FwwPatches.FindField(lciType, "playerId");

        var body = new MethodBody(setText) { InitLocals = true };
        var locStr = new VariableDefinition(module.TypeSystem.String);
        body.Variables.Add(locStr);
        var il = body.GetILProcessor();

        var lblRet = il.Create(OpCodes.Ret);
        var lblAssignText = il.Create(OpCodes.Nop);

        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Blt, lblRet));

        il.Append(il.Create(OpCodes.Ldarga_S, setText.Parameters[0]));
        il.Append(il.Create(OpCodes.Call, vrefs.Int32ToString));
        il.Append(il.Create(OpCodes.Stloc, locStr));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, uiLabelField));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.UILabelGetText));
        il.Append(il.Create(OpCodes.Ldloc, locStr));
        il.Append(il.Create(OpCodes.Call, vrefs.StringOpInequality));
        il.Append(il.Create(OpCodes.Brfalse, lblAssignText));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, uiPointField));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, lblAssignText));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, uiPointField));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetGameObject));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.12f));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, playerIdField));
        il.Append(il.Create(OpCodes.Call, getEclipseColor));
        il.Append(il.Create(OpCodes.Call, vrefs.TweenColorBegin));
        il.Append(il.Create(OpCodes.Pop));

        il.Append(lblAssignText);
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, uiLabelField));
        il.Append(il.Create(OpCodes.Ldloc, locStr));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.UILabelSetText));
        il.Append(lblRet);

        body.OptimizeMacros();
        setText.Body = body;
    }

    private static void PatchWindowModalAndTiming(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var winType = FwwPatches.FindType(module, "Window");

        var lockProc = FwwPatches.FindMethod(winType, "lockProcedure", p => p.Count == 1 && p[0].ParameterType.Name == "Boolean");
        EditBody(lockProc, (body, il) =>
        {
            foreach (var ins in body.Instructions)
            {
                if (ins.OpCode == OpCodes.Ldc_R4 && Math.Abs((float)ins.Operand - 0.5f) < 1e-4f)
                    ins.Operand = 0.24f;
            }
            for (int i = 0; i < body.Instructions.Count - 4; i++)
            {
                if (body.Instructions[i + 4].OpCode == OpCodes.Newobj
                    && body.Instructions[i + 4].Operand is MethodReference mr
                    && mr.DeclaringType.Name == "Color32"
                    && body.Instructions[i + 3].OpCode == OpCodes.Ldc_I4
                    && (int)body.Instructions[i + 3].Operand == 127)
                {
                    body.Instructions[i].OpCode = OpCodes.Ldc_I4;
                    body.Instructions[i].Operand = 13;
                    body.Instructions[i + 1].OpCode = OpCodes.Ldc_I4;
                    body.Instructions[i + 1].Operand = 14;
                    body.Instructions[i + 2].OpCode = OpCodes.Ldc_I4;
                    body.Instructions[i + 2].Operand = 17;
                    body.Instructions[i + 3].OpCode = OpCodes.Ldc_I4;
                    body.Instructions[i + 3].Operand = 200;
                }
            }
        });

        var show2 = FwwPatches.FindMethod(winType, "show", p => p.Count == 2 && p[0].ParameterType.Name == "Single" && p[1].ParameterType.Name == "Boolean");
        var hide0 = FwwPatches.FindMethod(winType, "hide", p => p.Count == 0);
        var doTweenOuter = winType.NestedTypes.Single(t => t.Name.StartsWith("$_doContentTween$"));
        var doTweenInner = doTweenOuter.NestedTypes.Single(t => t.Name == "$");
        var doTweenMoveNext = FwwPatches.FindMethod(doTweenInner, "MoveNext", p => p.Count == 0);

        foreach (var m in new[] { show2, hide0, doTweenMoveNext })
        {
            EditBody(m, (body, _) =>
            {
                foreach (var ins in body.Instructions)
                {
                    if (ins.OpCode == OpCodes.Ldc_R4 && Math.Abs((float)ins.Operand - 0.5f) < 1e-4f)
                        ins.Operand = 0.24f;
                }
            });
        }
    }

    private static MethodDefinition AddItemWindowGetStaggerDelay(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var iwType = FwwPatches.FindType(module, "ItemWindow");
        var method = new MethodDefinition(
            "getStaggerDelay",
            MethodAttributes.Public | MethodAttributes.HideBySig,
            module.TypeSystem.Single);

        var body = new MethodBody(method) { InitLocals = true };
        var locTr = new VariableDefinition(vrefs.TransformType);
        var locParent = new VariableDefinition(vrefs.TransformType);
        var locCount = new VariableDefinition(module.TypeSystem.Int32);
        var locIdx = new VariableDefinition(module.TypeSystem.Int32);
        var locTotal = new VariableDefinition(module.TypeSystem.Int32);
        body.Variables.Add(locTr);
        body.Variables.Add(locParent);
        body.Variables.Add(locCount);
        body.Variables.Add(locIdx);
        body.Variables.Add(locTotal);

        var il = body.GetILProcessor();
        var lblZero = il.Create(OpCodes.Nop);
        var lblLoopCond = il.Create(OpCodes.Nop);
        var lblLoopBody = il.Create(OpCodes.Nop);
        var lblDone = il.Create(OpCodes.Nop);

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Call, vrefs.ComponentGetTransform));
        il.Append(il.Create(OpCodes.Stloc, locTr));
        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformGetParent));
        il.Append(il.Create(OpCodes.Stloc, locParent));
        il.Append(il.Create(OpCodes.Ldloc, locParent));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, lblZero));

        il.Append(il.Create(OpCodes.Ldloc, locParent));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformGetChildCount));
        il.Append(il.Create(OpCodes.Stloc, locTotal));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Stloc, locIdx));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Stloc, locCount));
        il.Append(il.Create(OpCodes.Br, lblLoopCond));

        il.Append(lblLoopBody);
        il.Append(il.Create(OpCodes.Ldloc, locParent));
        il.Append(il.Create(OpCodes.Ldloc, locIdx));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformGetChild));
        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpEquality));
        il.Append(il.Create(OpCodes.Brtrue, lblDone));

        il.Append(il.Create(OpCodes.Ldloc, locCount));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Add));
        il.Append(il.Create(OpCodes.Stloc, locCount));

        il.Append(il.Create(OpCodes.Ldloc, locIdx));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Add));
        il.Append(il.Create(OpCodes.Stloc, locIdx));

        il.Append(lblLoopCond);
        il.Append(il.Create(OpCodes.Ldloc, locIdx));
        il.Append(il.Create(OpCodes.Ldloc, locTotal));
        il.Append(il.Create(OpCodes.Blt, lblLoopBody));

        il.Append(lblDone);
        var lblNoCap = il.Create(OpCodes.Nop);
        il.Append(il.Create(OpCodes.Ldloc, locCount));
        il.Append(il.Create(OpCodes.Ldc_I4_6));
        il.Append(il.Create(OpCodes.Ble, lblNoCap));
        il.Append(il.Create(OpCodes.Ldc_I4_6));
        il.Append(il.Create(OpCodes.Stloc, locCount));
        il.Append(lblNoCap);
        il.Append(il.Create(OpCodes.Ldloc, locCount));
        il.Append(il.Create(OpCodes.Conv_R4));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.035f));
        il.Append(il.Create(OpCodes.Mul));
        il.Append(il.Create(OpCodes.Ret));

        il.Append(lblZero);
        il.Append(il.Create(OpCodes.Ldc_R4, 0.0f));
        il.Append(il.Create(OpCodes.Ret));

        body.OptimizeMacros();
        method.Body = body;
        iwType.Methods.Add(method);
        return method;
    }

    private static void PatchItemWindowShowStagger(
        ModuleDefinition module,
        EclipseUnity4Refs vrefs,
        MethodDefinition getStagger)
    {
        var iwType = FwwPatches.FindType(module, "ItemWindow");
        var showOuter = iwType.NestedTypes.Single(t => t.Name.StartsWith("$show$"));
        var showInner = showOuter.NestedTypes.Single(t => t.Name == "$");
        var selfField = showInner.Fields.Single(f => f.FieldType.Name == "ItemWindow");
        var moveNext = FwwPatches.FindMethod(showInner, "MoveNext", p => p.Count == 0);

        EditBody(moveNext, (body, il) =>
        {
            foreach (var ins in body.Instructions)
            {
                if (ins.OpCode == OpCodes.Ldc_R4)
                {
                    float v = (float)ins.Operand;
                    if (Math.Abs(v - 0.2f) < 1e-4f || Math.Abs(v - 0.4f) < 1e-4f)
                        ins.Operand = 0.18f;
                }
            }

            var popsToPatch = new List<Instruction>();
            for (int i = 0; i < body.Instructions.Count - 1; i++)
            {
                if (body.Instructions[i].OpCode == OpCodes.Call
                    && body.Instructions[i].Operand is MethodReference mr
                    && mr.Name == "Begin"
                    && (mr.DeclaringType.Name == "TweenScale" || mr.DeclaringType.Name == "TweenPosition")
                    && body.Instructions[i + 1].OpCode == OpCodes.Pop)
                {
                    popsToPatch.Add(body.Instructions[i + 1]);
                }
            }
            if (popsToPatch.Count == 0)
                throw new InvalidOperationException("ItemWindow.$show$: Tween Begin Pop instructions not found");

            foreach (var popIns in popsToPatch)
            {
                var ldSelf = il.Create(OpCodes.Ldarg_0);
                var ldFld = il.Create(OpCodes.Ldfld, selfField);
                var callStg = il.Create(OpCodes.Callvirt, getStagger);
                var stDelay = il.Create(OpCodes.Stfld, vrefs.UITweenerDelayField);
                il.Replace(popIns, ldSelf);
                il.InsertAfter(ldSelf, ldFld);
                il.InsertAfter(ldFld, callStg);
                il.InsertAfter(callStg, stDelay);
            }
        });
    }

    private static MethodDefinition AddUnitButtonApplyUpgradeStagger(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var ubType = FwwPatches.FindType(module, "UnitButton");
        var upgradesField = FwwPatches.FindField(ubType, "upgrades");
        var blType = upgradesField.FieldType.GetElementType().Resolve();
        var containerField = FwwPatches.FindField(blType, "container");

        var method = new MethodDefinition(
            "applyUpgradeStagger",
            MethodAttributes.Private | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        method.Parameters.Add(new ParameterDefinition("slotIndex", ParameterAttributes.None, module.TypeSystem.Int32));

        var body = new MethodBody(method) { InitLocals = true };
        var locTr = new VariableDefinition(vrefs.TransformType);
        var locTs = new VariableDefinition(vrefs.TweenScaleType);
        body.Variables.Add(locTr);
        body.Variables.Add(locTs);

        var il = body.GetILProcessor();
        var lblRet = il.Create(OpCodes.Ret);

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, upgradesField));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldelem_Ref));
        il.Append(il.Create(OpCodes.Ldfld, containerField));
        il.Append(il.Create(OpCodes.Stloc, locTr));

        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, lblRet));

        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Ldtoken, vrefs.UIWidgetType));
        il.Append(il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetComponentByType));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brtrue, lblRet));

        il.Append(il.Create(OpCodes.Ldloc, locTr));
        foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 0.94f, 0.94f, 1.0f))
            il.Append(ins);
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));

        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetGameObject));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.18f));
        foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 1.0f, 1.0f, 1.0f))
            il.Append(ins);
        il.Append(il.Create(OpCodes.Call, vrefs.TweenScaleBegin));
        il.Append(il.Create(OpCodes.Stloc, locTs));

        il.Append(il.Create(OpCodes.Ldloc, locTs));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Conv_R4));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.035f));
        il.Append(il.Create(OpCodes.Mul));
        il.Append(il.Create(OpCodes.Stfld, vrefs.UITweenerDelayField));

        il.Append(lblRet);
        body.OptimizeMacros();
        method.Body = body;
        ubType.Methods.Add(method);
        return method;
    }

    private static void PatchUnitButtonShowUpgradesStagger(ModuleDefinition module, MethodDefinition applyStagger)
    {
        var ubType = FwwPatches.FindType(module, "UnitButton");
        var showUpgrades = FwwPatches.FindMethod(ubType, "showUpgrades", p => p.Count == 0);

        EditBody(showUpgrades, (body, il) =>
        {
            var showCall = body.Instructions.FirstOrDefault(
                ins => (ins.OpCode == OpCodes.Call || ins.OpCode == OpCodes.Callvirt)
                    && ins.Operand is MethodReference mr && mr.Name == "show" && mr.DeclaringType.Name == "UnitButton")
                ?? throw new InvalidOperationException("UnitButton.showUpgrades: this.show() call not found");

            var startUpCall = body.Instructions.FirstOrDefault(
                ins => (ins.OpCode == OpCodes.Call || ins.OpCode == OpCodes.Callvirt)
                    && ins.Operand is MethodReference mr && mr.Name == "startUpgrade")
                ?? throw new InvalidOperationException("UnitButton.showUpgrades: startUpgrade(j) call not found");
            var ldJ = startUpCall.Previous!;
            if (ldJ.OpCode != OpCodes.Ldloc)
                throw new InvalidOperationException($"UnitButton.showUpgrades: expected Ldloc before startUpgrade, got {ldJ.OpCode}");
            var varJ = (VariableDefinition)ldJ.Operand;

            var c1 = il.Create(OpCodes.Ldarg_0);
            var c2 = il.Create(OpCodes.Ldloc, varJ);
            var c3 = il.Create(OpCodes.Call, applyStagger);
            il.InsertAfter(showCall, c1);
            il.InsertAfter(c1, c2);
            il.InsertAfter(c2, c3);
        });
    }

    // =========================================================================
    // 7. Faz 3 KİLİT-5 & VETO-11: 0.40s Cold Silver-Ash (#C8D0DC) Ambush Rune Warning
    // =========================================================================

    private static MethodDefinition AddNeutralBotSpawnSilverAshRuneWarning(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var nbType = FwwPatches.FindType(module, "NeutralBot");
        var method = new MethodDefinition(
            "spawnSilverAshRuneWarning",
            MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        method.Parameters.Add(new ParameterDefinition("worldPos", ParameterAttributes.None, vrefs.Vector3Type));
        method.Parameters.Add(new ParameterDefinition("radius", ParameterAttributes.None, module.TypeSystem.Single));

        var body = new MethodBody(method) { InitLocals = true };
        var locPrefab = new VariableDefinition(vrefs.GameObjectType);
        var locGo = new VariableDefinition(vrefs.GameObjectType);
        var locTr = new VariableDefinition(vrefs.TransformType);
        var locRad = new VariableDefinition(module.TypeSystem.Single);
        var locD0 = new VariableDefinition(module.TypeSystem.Single);
        var locD1 = new VariableDefinition(module.TypeSystem.Single);
        body.Variables.Add(locPrefab);
        body.Variables.Add(locGo);
        body.Variables.Add(locTr);
        body.Variables.Add(locRad);
        body.Variables.Add(locD0);
        body.Variables.Add(locD1);

        var il = body.GetILProcessor();
        var lblRet = il.Create(OpCodes.Ret);
        var lblRadOk = il.Create(OpCodes.Nop);

        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Stloc, locRad));
        il.Append(il.Create(OpCodes.Ldloc, locRad));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.2f));
        il.Append(il.Create(OpCodes.Bgt, lblRadOk));
        il.Append(il.Create(OpCodes.Ldc_R4, 3.5f));
        il.Append(il.Create(OpCodes.Stloc, locRad));

        il.Append(lblRadOk);
        il.Append(il.Create(OpCodes.Ldstr, "Prefabs/Fillings/Circle"));
        il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
        il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
        il.Append(il.Create(OpCodes.Stloc, locPrefab));
        il.Append(il.Create(OpCodes.Ldloc, locPrefab));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, lblRet));

        il.Append(il.Create(OpCodes.Ldloc, locPrefab));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectInstantiate1));
        il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
        il.Append(il.Create(OpCodes.Stloc, locGo));
        il.Append(il.Create(OpCodes.Ldloc, locGo));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, lblRet));

        il.Append(il.Create(OpCodes.Ldloc, locGo));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetTransform));
        il.Append(il.Create(OpCodes.Stloc, locTr));

        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Ldarga_S, method.Parameters[0]));
        il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3XField));
        il.Append(il.Create(OpCodes.Ldarga_S, method.Parameters[0]));
        il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3YField));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.16f));
        il.Append(il.Create(OpCodes.Add));
        il.Append(il.Create(OpCodes.Ldarga_S, method.Parameters[0]));
        il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3ZField));
        il.Append(il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetPosition));

        il.Append(il.Create(OpCodes.Ldloc, locTr));
        foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 0.0f, 0.0f, 0.0f))
            il.Append(ins);
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalEulerAngles));

        il.Append(il.Create(OpCodes.Ldloc, locRad));
        il.Append(il.Create(OpCodes.Ldc_R4, 1.65f));
        il.Append(il.Create(OpCodes.Mul));
        il.Append(il.Create(OpCodes.Stloc, locD0));
        il.Append(il.Create(OpCodes.Ldloc, locRad));
        il.Append(il.Create(OpCodes.Ldc_R4, 2.0f));
        il.Append(il.Create(OpCodes.Mul));
        il.Append(il.Create(OpCodes.Stloc, locD1));

        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Ldloc, locD0));
        il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
        il.Append(il.Create(OpCodes.Ldloc, locD0));
        il.Append(il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));

        il.Append(il.Create(OpCodes.Ldloc, locGo));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.40f));
        il.Append(il.Create(OpCodes.Ldloc, locD1));
        il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
        il.Append(il.Create(OpCodes.Ldloc, locD1));
        il.Append(il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3));
        il.Append(il.Create(OpCodes.Call, vrefs.TweenScaleBegin));
        il.Append(il.Create(OpCodes.Pop));

        il.Append(il.Create(OpCodes.Ldloc, locGo));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.85f));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectDestroyTimed));

        il.Append(lblRet);
        body.OptimizeMacros();
        method.Body = body;
        nbType.Methods.Add(method);
        return method;
    }

    private static MethodDefinition AddNeutralBotAnimationKillTelegraph(
        ModuleDefinition module,
        EclipseUnity4Refs vrefs,
        MethodDefinition spawnRune)
    {
        var nbakType = FwwPatches.FindType(module, "NeutralBotAnimationKill");
        var checkPointField = FwwPatches.FindField(nbakType, "checkPoint");
        var radiusField = FwwPatches.FindField(nbakType, "radius");

        var method = new MethodDefinition(
            "OnAnimationTelegraph",
            MethodAttributes.Public | MethodAttributes.Virtual | MethodAttributes.NewSlot | MethodAttributes.HideBySig,
            module.TypeSystem.Void);

        var body = new MethodBody(method) { InitLocals = false };
        var il = body.GetILProcessor();
        var lblRet = il.Create(OpCodes.Ret);

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, checkPointField));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, lblRet));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, checkPointField));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformGetPosition));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, radiusField));
        il.Append(il.Create(OpCodes.Call, spawnRune));

        il.Append(lblRet);
        body.OptimizeMacros();
        method.Body = body;
        nbakType.Methods.Add(method);
        return method;
    }

    private static void PatchNeutralBotAmbushHooks(
        ModuleDefinition module,
        EclipseUnity4Refs vrefs,
        MethodDefinition spawnRune)
    {
        var nbtType = FwwPatches.FindType(module, "NeutralBotTrigger");
        var checkRadField = FwwPatches.FindField(nbtType, "checkRadius");
        var nbtOnTrig = FwwPatches.FindMethod(nbtType, "OnTrigger", p => p.Count == 0);
        EditBody(nbtOnTrig, (body, il) =>
        {
            var botCall = body.Instructions.FirstOrDefault(
                ins => (ins.OpCode == OpCodes.Call || ins.OpCode == OpCodes.Callvirt)
                    && ins.Operand is MethodReference mr && mr.Name == "OnTrigger" && mr.DeclaringType.Name == "NeutralBot")
                ?? throw new InvalidOperationException("NeutralBotTrigger.OnTrigger: bot.OnTrigger call not found");

            var anchor = botCall.Previous!.Previous!;
            var seq = new Instruction[]
            {
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Call, vrefs.ComponentGetTransform),
                il.Create(OpCodes.Callvirt, vrefs.TransformGetPosition),
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, checkRadField),
                il.Create(OpCodes.Call, spawnRune),
            };
            foreach (var ins in seq)
                il.InsertBefore(anchor, ins);
        });

        var nbrType = FwwPatches.FindType(module, "NeutralBotRadius");
        var nbType = FwwPatches.FindType(module, "NeutralBot");
        var startPtField = FwwPatches.FindField(nbrType, "startPoint");
        var condField = FwwPatches.FindField(nbType, "condition");
        var nbrCond = FwwPatches.FindMethod(nbrType, "OnCondition", p => p.Count == 0);
        EditBody(nbrCond, (body, il) =>
        {
            var first = body.Instructions[0];
            var lblDone = il.Create(OpCodes.Nop);
            var seq = new Instruction[]
            {
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, condField),
                il.Create(OpCodes.Ldc_I4_1), // Condition.OnStart == 1
                il.Create(OpCodes.Beq, lblDone),
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, startPtField),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brfalse, lblDone),
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, startPtField),
                il.Create(OpCodes.Callvirt, vrefs.TransformGetPosition),
                il.Create(OpCodes.Ldc_R4, 4.5f),
                il.Create(OpCodes.Call, spawnRune),
                lblDone,
            };
            foreach (var ins in seq)
                il.InsertBefore(first, ins);
        });
    }

    // =========================================================================
    // 8. Faz 4 Castles: Hearth, 4-Stage Anti-Buff Shrinking Damage, 3-Phase Collapse
    // =========================================================================

    private static void PatchBuildingMainCastleAndTurretHooks(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var bmType = FwwPatches.FindType(module, "BuildingMain");
        var buildingTypeField = FwwPatches.FindField(bmType, "buildingType");
        var playerIdField = FwwPatches.FindField(bmType, "playerId");
        var lifesField = FwwPatches.FindField(bmType, "lifes");
        var lifesMaxField = FwwPatches.FindField(bmType, "lifesMax");
        var castleUnitsInsideField = FwwPatches.FindField(bmType, "castleUnitsInside");
        var castleUnitsMaxField = FwwPatches.FindField(bmType, "castleUnitsMax");
        var fire25Field = FwwPatches.FindField(bmType, "fire25");
        var fire50Field = FwwPatches.FindField(bmType, "fire50");
        var fire75Field = FwwPatches.FindField(bmType, "fire75");
        var applyEclipseTowerMat = FwwPatches.FindMethod(bmType, "applyEclipseTowerMaterial", p => p.Count == 0);

        // 1. BuildingMain.updateEclipseCastleState()
        var updateCastleState = new MethodDefinition(
            "updateEclipseCastleState",
            MethodAttributes.Public | MethodAttributes.Virtual | MethodAttributes.NewSlot | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        {
            var body = new MethodBody(updateCastleState) { InitLocals = true };
            var locHpProc = new VariableDefinition(module.TypeSystem.Single);
            var locInfLeft = new VariableDefinition(module.TypeSystem.Single);
            var locEffProc = new VariableDefinition(module.TypeSystem.Single);
            var locScale = new VariableDefinition(module.TypeSystem.Single);
            var locHtr = new VariableDefinition(vrefs.TransformType);
            body.Variables.Add(locHpProc);
            body.Variables.Add(locInfLeft);
            body.Variables.Add(locEffProc);
            body.Variables.Add(locScale);
            body.Variables.Add(locHtr);

            var il = body.GetILProcessor();
            var lblRet = il.Create(OpCodes.Ret);
            var lblHpCalc = il.Create(OpCodes.Nop);
            var lblHpDone = il.Create(OpCodes.Nop);
            var lblInfCalc = il.Create(OpCodes.Nop);
            var lblInfDone = il.Create(OpCodes.Nop);
            var lblCheck50 = il.Create(OpCodes.Nop);
            var lblCheck25 = il.Create(OpCodes.Nop);
            var lblCrit = il.Create(OpCodes.Nop);
            var lblApplyHearth = il.Create(OpCodes.Nop);

            // if (this.buildingType != BuildingType.Castle (0)) return;
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, buildingTypeField));
            il.Append(il.Create(OpCodes.Brtrue, lblRet));

            // hpProc = (lifesMax > 0f) ? (lifes * 100f / lifesMax) : 100f;
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, lifesMaxField));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.0f));
            il.Append(il.Create(OpCodes.Bgt, lblHpCalc));
            il.Append(il.Create(OpCodes.Ldc_R4, 100.0f));
            il.Append(il.Create(OpCodes.Stloc, locHpProc));
            il.Append(il.Create(OpCodes.Br, lblHpDone));

            il.Append(lblHpCalc);
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, lifesField));
            il.Append(il.Create(OpCodes.Ldc_R4, 100.0f));
            il.Append(il.Create(OpCodes.Mul));
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, lifesMaxField));
            il.Append(il.Create(OpCodes.Div));
            il.Append(il.Create(OpCodes.Stloc, locHpProc));

            // infiltrateLeft = (castleUnitsMax > 0) ? (100f - 100f * castleUnitsInside / castleUnitsMax) : 100f;
            il.Append(lblHpDone);
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, castleUnitsMaxField));
            il.Append(il.Create(OpCodes.Ldc_I4_0));
            il.Append(il.Create(OpCodes.Bgt, lblInfCalc));
            il.Append(il.Create(OpCodes.Ldc_R4, 100.0f));
            il.Append(il.Create(OpCodes.Stloc, locInfLeft));
            il.Append(il.Create(OpCodes.Br, lblInfDone));

            il.Append(lblInfCalc);
            il.Append(il.Create(OpCodes.Ldc_R4, 100.0f));
            il.Append(il.Create(OpCodes.Ldc_R4, 100.0f));
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, castleUnitsInsideField));
            il.Append(il.Create(OpCodes.Conv_R4));
            il.Append(il.Create(OpCodes.Mul));
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, castleUnitsMaxField));
            il.Append(il.Create(OpCodes.Conv_R4));
            il.Append(il.Create(OpCodes.Div));
            il.Append(il.Create(OpCodes.Sub));
            il.Append(il.Create(OpCodes.Stloc, locInfLeft));

            // effProc = Mathf.Min(hpProc, infiltrateLeft);
            il.Append(lblInfDone);
            il.Append(il.Create(OpCodes.Ldloc, locHpProc));
            il.Append(il.Create(OpCodes.Ldloc, locInfLeft));
            il.Append(il.Create(OpCodes.Call, vrefs.MathfMinFloat));
            il.Append(il.Create(OpCodes.Stloc, locEffProc));

            void EmitPlayFire(FieldDefinition fireField)
            {
                var lblSkip = il.Create(OpCodes.Nop);
                il.Append(il.Create(OpCodes.Ldarg_0));
                il.Append(il.Create(OpCodes.Ldfld, fireField));
                il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
                il.Append(il.Create(OpCodes.Brfalse, lblSkip));
                il.Append(il.Create(OpCodes.Ldarg_0));
                il.Append(il.Create(OpCodes.Ldfld, fireField));
                il.Append(il.Create(OpCodes.Callvirt, vrefs.ParticleSystemPlay));
                il.Append(lblSkip);
            }

            // Stage 1: effProc > 75f -> scale 7.2f
            il.Append(il.Create(OpCodes.Ldloc, locEffProc));
            il.Append(il.Create(OpCodes.Ldc_R4, 75.0f));
            il.Append(il.Create(OpCodes.Ble_Un, lblCheck50));
            il.Append(il.Create(OpCodes.Ldc_R4, 7.2f));
            il.Append(il.Create(OpCodes.Stloc, locScale));
            il.Append(il.Create(OpCodes.Br, lblApplyHearth));

            // Stage 2: 50f < effProc <= 75f -> scale 6.2f + fire25.Play()
            il.Append(lblCheck50);
            il.Append(il.Create(OpCodes.Ldloc, locEffProc));
            il.Append(il.Create(OpCodes.Ldc_R4, 50.0f));
            il.Append(il.Create(OpCodes.Ble_Un, lblCheck25));
            il.Append(il.Create(OpCodes.Ldc_R4, 6.2f));
            il.Append(il.Create(OpCodes.Stloc, locScale));
            EmitPlayFire(fire25Field);
            il.Append(il.Create(OpCodes.Br, lblApplyHearth));

            // Stage 3: 25f < effProc <= 50f -> scale 4.8f + fire25/50.Play()
            il.Append(lblCheck25);
            il.Append(il.Create(OpCodes.Ldloc, locEffProc));
            il.Append(il.Create(OpCodes.Ldc_R4, 25.0f));
            il.Append(il.Create(OpCodes.Ble_Un, lblCrit));
            il.Append(il.Create(OpCodes.Ldc_R4, 4.8f));
            il.Append(il.Create(OpCodes.Stloc, locScale));
            EmitPlayFire(fire25Field);
            EmitPlayFire(fire50Field);
            il.Append(il.Create(OpCodes.Br, lblApplyHearth));

            // Stage 4: 0..25f -> scale 3.2f + fire25/50/75.Play()
            il.Append(lblCrit);
            il.Append(il.Create(OpCodes.Ldc_R4, 3.2f));
            il.Append(il.Create(OpCodes.Stloc, locScale));
            EmitPlayFire(fire25Field);
            EmitPlayFire(fire50Field);
            EmitPlayFire(fire75Field);

            il.Append(lblApplyHearth);
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Call, vrefs.ComponentGetTransform));
            il.Append(il.Create(OpCodes.Ldstr, "EclipseCastleHearth"));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformFind));
            il.Append(il.Create(OpCodes.Stloc, locHtr));
            il.Append(il.Create(OpCodes.Ldloc, locHtr));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldloc, locHtr));
            il.Append(il.Create(OpCodes.Ldloc, locScale));
            il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
            il.Append(il.Create(OpCodes.Ldloc, locScale));
            il.Append(il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));

            il.Append(lblRet);
            body.OptimizeMacros();
            updateCastleState.Body = body;
            bmType.Methods.Add(updateCastleState);
        }

        // 2. BuildingMain.playEclipseCastleCollapse()
        var playCastleCollapse = new MethodDefinition(
            "playEclipseCastleCollapse",
            MethodAttributes.Public | MethodAttributes.Virtual | MethodAttributes.NewSlot | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        {
            var body = new MethodBody(playCastleCollapse) { InitLocals = true };
            var locSelfTr = new VariableDefinition(vrefs.TransformType);
            var locHtr = new VariableDefinition(vrefs.TransformType);
            var locBasePos = new VariableDefinition(vrefs.Vector3Type);
            var locPrefab = new VariableDefinition(vrefs.GameObjectType);
            var locHearthMat = new VariableDefinition(vrefs.MaterialType);
            var locAshMat = new VariableDefinition(vrefs.MaterialType);
            var locGo = new VariableDefinition(vrefs.GameObjectType);
            var locTr = new VariableDefinition(vrefs.TransformType);
            var locMr = new VariableDefinition(vrefs.MeshRendererType);
            var locTs = new VariableDefinition(vrefs.TweenScaleType);
            body.Variables.Add(locSelfTr);
            body.Variables.Add(locHtr);
            body.Variables.Add(locBasePos);
            body.Variables.Add(locPrefab);
            body.Variables.Add(locHearthMat);
            body.Variables.Add(locAshMat);
            body.Variables.Add(locGo);
            body.Variables.Add(locTr);
            body.Variables.Add(locMr);
            body.Variables.Add(locTs);

            var il = body.GetILProcessor();
            var lblRet = il.Create(OpCodes.Ret);
            var lblAfterHearth = il.Create(OpCodes.Nop);
            var lblLoadP1 = il.Create(OpCodes.Nop);
            var lblLoadHearthDone = il.Create(OpCodes.Nop);
            var lblPhase2 = il.Create(OpCodes.Nop);
            var lblPhase3 = il.Create(OpCodes.Nop);

            // if (this.buildingType != BuildingType.Castle (0)) return;
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, buildingTypeField));
            il.Append(il.Create(OpCodes.Brtrue, lblRet));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Call, vrefs.ComponentGetTransform));
            il.Append(il.Create(OpCodes.Stloc, locSelfTr));
            il.Append(il.Create(OpCodes.Ldloc, locSelfTr));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            // Extinguish & destroy "EclipseCastleHearth" (0% emission quench!)
            il.Append(il.Create(OpCodes.Ldloc, locSelfTr));
            il.Append(il.Create(OpCodes.Ldstr, "EclipseCastleHearth"));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformFind));
            il.Append(il.Create(OpCodes.Stloc, locHtr));
            il.Append(il.Create(OpCodes.Ldloc, locHtr));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblAfterHearth));

            il.Append(il.Create(OpCodes.Ldloc, locHtr));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetGameObject));
            il.Append(il.Create(OpCodes.Ldc_I4_0));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectSetActive));

            il.Append(il.Create(OpCodes.Ldloc, locHtr));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetGameObject));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectDestroy1));

            il.Append(lblAfterHearth);
            il.Append(il.Create(OpCodes.Ldloc, locSelfTr));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformGetPosition));
            il.Append(il.Create(OpCodes.Stloc, locBasePos));

            il.Append(il.Create(OpCodes.Ldstr, "Prefabs/Fillings/Circle"));
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locPrefab));
            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            // Load hearthMat (P2 vs P1) and ashMat (RebuildAshVortex)
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, playerIdField));
            il.Append(il.Create(OpCodes.Ldc_I4_2));
            il.Append(il.Create(OpCodes.Bne_Un, lblLoadP1));
            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/CastleHearthP2"));
            il.Append(il.Create(OpCodes.Br, lblLoadHearthDone));
            il.Append(lblLoadP1);
            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/CastleHearthP1"));
            il.Append(lblLoadHearthDone);
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MaterialType));
            il.Append(il.Create(OpCodes.Stloc, locHearthMat));

            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/RebuildAshVortex"));
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MaterialType));
            il.Append(il.Create(OpCodes.Stloc, locAshMat));

            void EmitAssignRendererMaterial(VariableDefinition matVar)
            {
                var lblSkipMat = il.Create(OpCodes.Nop);
                il.Append(il.Create(OpCodes.Ldloc, locGo));
                il.Append(il.Create(OpCodes.Ldtoken, vrefs.MeshRendererType));
                il.Append(il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle));
                il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetComponentByType));
                il.Append(il.Create(OpCodes.Isinst, vrefs.MeshRendererType));
                il.Append(il.Create(OpCodes.Stloc, locMr));
                il.Append(il.Create(OpCodes.Ldloc, locMr));
                il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
                il.Append(il.Create(OpCodes.Brfalse, lblSkipMat));
                il.Append(il.Create(OpCodes.Ldloc, matVar));
                il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
                il.Append(il.Create(OpCodes.Brfalse, lblSkipMat));
                il.Append(il.Create(OpCodes.Ldloc, locMr));
                il.Append(il.Create(OpCodes.Ldloc, matVar));
                il.Append(il.Create(OpCodes.Callvirt, vrefs.RendererSetSharedMaterial));
                il.Append(lblSkipMat);
            }

            void EmitPlaceWorldCircle(string name, float yOffset, float initScale)
            {
                il.Append(il.Create(OpCodes.Ldloc, locGo));
                il.Append(il.Create(OpCodes.Ldstr, name));
                il.Append(il.Create(OpCodes.Callvirt, vrefs.UnityObjectSetName));

                il.Append(il.Create(OpCodes.Ldloc, locGo));
                il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetTransform));
                il.Append(il.Create(OpCodes.Stloc, locTr));

                il.Append(il.Create(OpCodes.Ldloc, locTr));
                il.Append(il.Create(OpCodes.Ldloca_S, locBasePos));
                il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3XField));
                il.Append(il.Create(OpCodes.Ldloca_S, locBasePos));
                il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3YField));
                il.Append(il.Create(OpCodes.Ldc_R4, yOffset));
                il.Append(il.Create(OpCodes.Add));
                il.Append(il.Create(OpCodes.Ldloca_S, locBasePos));
                il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3ZField));
                il.Append(il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3));
                il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetPosition));

                il.Append(il.Create(OpCodes.Ldloc, locTr));
                foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 0.0f, 0.0f, 0.0f))
                    il.Append(ins);
                il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalEulerAngles));

                il.Append(il.Create(OpCodes.Ldloc, locTr));
                foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, initScale, 1.0f, initScale))
                    il.Append(ins);
                il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));
            }

            // Phase 1: Implosion ring (0..0.30s, scale 8.5 -> 1.2, Destroy 0.31f)
            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectInstantiate1));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locGo));
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblPhase2));
            EmitPlaceWorldCircle("EclipseCastleImplosion", 0.28f, 8.5f);
            EmitAssignRendererMaterial(locHearthMat);
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.30f));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 1.2f, 1.0f, 1.2f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Call, vrefs.TweenScaleBegin));
            il.Append(il.Create(OpCodes.Pop));
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.31f));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectDestroyTimed));

            // Phase 2: Diamond-Ring Corona Shockwave (delay=0.30f, duration=0.35f, scale 1.5 -> 26.0, Destroy 0.70f)
            il.Append(lblPhase2);
            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectInstantiate1));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locGo));
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblPhase3));
            EmitPlaceWorldCircle("EclipseCastleShockwave", 0.32f, 1.5f);
            EmitAssignRendererMaterial(locHearthMat);
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.35f));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 26.0f, 1.0f, 26.0f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Call, vrefs.TweenScaleBegin));
            il.Append(il.Create(OpCodes.Stloc, locTs));
            il.Append(il.Create(OpCodes.Ldloc, locTs));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.30f));
            il.Append(il.Create(OpCodes.Stfld, vrefs.UITweenerDelayField));
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.70f));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectDestroyTimed));

            // Phase 3: Permanent Cold Charcoal Crater (RebuildAshVortex, scale 8.0, 0% emission)
            il.Append(lblPhase3);
            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectInstantiate1));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locGo));
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));
            EmitPlaceWorldCircle("EclipseCastleCrater", 0.20f, 8.0f);
            EmitAssignRendererMaterial(locAshMat);

            il.Append(lblRet);
            body.OptimizeMacros();
            playCastleCollapse.Body = body;
            bmType.Methods.Add(playCastleCollapse);
        }

        // Hook A: BuildingMain.startTurret -> append this.applyEclipseTowerMaterial()
        var startTurret = FwwPatches.FindMethod(bmType, "startTurret", p => p.Count == 1);
        EditBody(startTurret, (body, il) =>
        {
            AppendBeforeFinalReturn(body, il, [
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Callvirt, applyEclipseTowerMat),
            ]);
        });

        // Hook B: BuildingMain.initBuilding -> create "EclipseCastleHearth" before updateLifes()
        var initBuilding = FwwPatches.FindMethod(bmType, "initBuilding", p => p.Count == 0);
        EditBody(initBuilding, (body, il) =>
        {
            body.InitLocals = true;
            var updateLifesCall = body.Instructions.FirstOrDefault(
                ins => (ins.OpCode == OpCodes.Call || ins.OpCode == OpCodes.Callvirt)
                    && ins.Operand is MethodReference mr && mr.Name == "updateLifes")
                ?? throw new InvalidOperationException("BuildingMain.initBuilding: updateLifes() call not found");
            var anchor = updateLifesCall.Previous!; // ldarg.0 before callvirt updateLifes

            var locSelfTr = new VariableDefinition(vrefs.TransformType);
            var locPrefab = new VariableDefinition(vrefs.GameObjectType);
            var locGo = new VariableDefinition(vrefs.GameObjectType);
            var locHtr = new VariableDefinition(vrefs.TransformType);
            var locPos = new VariableDefinition(vrefs.Vector3Type);
            var locMr = new VariableDefinition(vrefs.MeshRendererType);
            var locMat = new VariableDefinition(vrefs.MaterialType);
            body.Variables.Add(locSelfTr);
            body.Variables.Add(locPrefab);
            body.Variables.Add(locGo);
            body.Variables.Add(locHtr);
            body.Variables.Add(locPos);
            body.Variables.Add(locMr);
            body.Variables.Add(locMat);

            var lblSkip = il.Create(OpCodes.Nop);
            var lblMatP1 = il.Create(OpCodes.Nop);
            var lblMatLoad = il.Create(OpCodes.Nop);

            var seq = new List<Instruction>
            {
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, buildingTypeField),
                il.Create(OpCodes.Brtrue, lblSkip), // BuildingType.Castle == 0

                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Call, vrefs.ComponentGetTransform),
                il.Create(OpCodes.Stloc, locSelfTr),
                il.Create(OpCodes.Ldloc, locSelfTr),
                il.Create(OpCodes.Ldstr, "EclipseCastleHearth"),
                il.Create(OpCodes.Callvirt, vrefs.TransformFind),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brtrue, lblSkip),

                il.Create(OpCodes.Ldstr, "Prefabs/Fillings/Circle"),
                il.Create(OpCodes.Call, vrefs.ResourcesLoadString),
                il.Create(OpCodes.Isinst, vrefs.GameObjectType),
                il.Create(OpCodes.Stloc, locPrefab),
                il.Create(OpCodes.Ldloc, locPrefab),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brfalse, lblSkip),

                il.Create(OpCodes.Ldloc, locPrefab),
                il.Create(OpCodes.Call, vrefs.UnityObjectInstantiate1),
                il.Create(OpCodes.Isinst, vrefs.GameObjectType),
                il.Create(OpCodes.Stloc, locGo),
                il.Create(OpCodes.Ldloc, locGo),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brfalse, lblSkip),

                il.Create(OpCodes.Ldloc, locGo),
                il.Create(OpCodes.Ldstr, "EclipseCastleHearth"),
                il.Create(OpCodes.Callvirt, vrefs.UnityObjectSetName),

                il.Create(OpCodes.Ldloc, locGo),
                il.Create(OpCodes.Callvirt, vrefs.GameObjectGetTransform),
                il.Create(OpCodes.Stloc, locHtr),

                il.Create(OpCodes.Ldloc, locHtr),
                il.Create(OpCodes.Ldloc, locSelfTr),
                il.Create(OpCodes.Callvirt, vrefs.TransformSetParent),

                il.Create(OpCodes.Ldloc, locSelfTr),
                il.Create(OpCodes.Callvirt, vrefs.TransformGetPosition),
                il.Create(OpCodes.Stloc, locPos),

                il.Create(OpCodes.Ldloc, locHtr),
                il.Create(OpCodes.Ldloca_S, locPos),
                il.Create(OpCodes.Ldfld, vrefs.Vector3XField),
                il.Create(OpCodes.Ldloca_S, locPos),
                il.Create(OpCodes.Ldfld, vrefs.Vector3YField),
                il.Create(OpCodes.Ldc_R4, 0.24f),
                il.Create(OpCodes.Add),
                il.Create(OpCodes.Ldloca_S, locPos),
                il.Create(OpCodes.Ldfld, vrefs.Vector3ZField),
                il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3),
                il.Create(OpCodes.Callvirt, vrefs.TransformSetPosition),

                il.Create(OpCodes.Ldloc, locHtr),
            };
            seq.AddRange(EmitNewVec3(il, vrefs.Vector3Ctor3, 0.0f, 0.0f, 0.0f));
            seq.Add(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalEulerAngles));

            seq.Add(il.Create(OpCodes.Ldloc, locHtr));
            seq.AddRange(EmitNewVec3(il, vrefs.Vector3Ctor3, 7.2f, 1.0f, 7.2f));
            seq.Add(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));

            seq.AddRange([
                il.Create(OpCodes.Ldloc, locGo),
                il.Create(OpCodes.Ldtoken, vrefs.MeshRendererType),
                il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle),
                il.Create(OpCodes.Callvirt, vrefs.GameObjectGetComponentByType),
                il.Create(OpCodes.Isinst, vrefs.MeshRendererType),
                il.Create(OpCodes.Stloc, locMr),

                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, playerIdField),
                il.Create(OpCodes.Ldc_I4_2),
                il.Create(OpCodes.Bne_Un, lblMatP1),
                il.Create(OpCodes.Ldstr, "Materials/Buildings/CastleHearthP2"),
                il.Create(OpCodes.Br, lblMatLoad),
                lblMatP1,
                il.Create(OpCodes.Ldstr, "Materials/Buildings/CastleHearthP1"),
                lblMatLoad,
                il.Create(OpCodes.Call, vrefs.ResourcesLoadString),
                il.Create(OpCodes.Isinst, vrefs.MaterialType),
                il.Create(OpCodes.Stloc, locMat),

                il.Create(OpCodes.Ldloc, locMr),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brfalse, lblSkip),
                il.Create(OpCodes.Ldloc, locMat),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brfalse, lblSkip),
                il.Create(OpCodes.Ldloc, locMr),
                il.Create(OpCodes.Ldloc, locMat),
                il.Create(OpCodes.Callvirt, vrefs.RendererSetSharedMaterial),
                lblSkip,
            ]);

            foreach (var ins in seq)
                il.InsertBefore(anchor, ins);
        });

        // Hook C: BuildingMain.updateLifes & BuildingMain.updateParticlesFire -> call updateEclipseCastleState()
        var updateLifes = FwwPatches.FindMethod(bmType, "updateLifes", p => p.Count == 0);
        var updateParticlesFire = FwwPatches.FindMethod(bmType, "updateParticlesFire", p => p.Count == 0);
        foreach (var m in new[] { updateLifes, updateParticlesFire })
        {
            EditBody(m, (body, il) =>
            {
                AppendBeforeFinalReturn(body, il, [
                    il.Create(OpCodes.Ldarg_0),
                    il.Create(OpCodes.Callvirt, updateCastleState),
                ]);
            });
        }

        // Hook D: BuildingMain.unitInside -> call playEclipseCastleCollapse() when castleUnitsInside >= castleUnitsMax
        var unitInside = FwwPatches.FindMethod(bmType, "unitInside", p => p.Count == 3);
        EditBody(unitInside, (body, il) =>
        {
            var fireDestroyLd = body.Instructions.FirstOrDefault(
                ins => ins.OpCode == OpCodes.Ldfld && ins.Operand is FieldReference fr && fr.Name == "fireDestroy")
                ?? throw new InvalidOperationException("BuildingMain.unitInside: fireDestroy field load not found");
            var anchor = fireDestroyLd.Previous!; // ldarg.0 before ldfld fireDestroy
            il.InsertBefore(anchor, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(anchor, il.Create(OpCodes.Callvirt, playCastleCollapse));
        });

        // Hook E: BuildingMain.destroyRPC(bool) -> call playEclipseCastleCollapse() in else (Castle) branch before Destroy(gameObject)
        var destroyRpc = FwwPatches.FindMethod(bmType, "destroyRPC", p => p.Count == 1);
        EditBody(destroyRpc, (body, il) =>
        {
            Instruction? bneToElse = null;
            for (int i = 0; i < body.Instructions.Count - 2; i++)
            {
                if (body.Instructions[i].OpCode == OpCodes.Ldfld
                    && body.Instructions[i].Operand is FieldReference fr && fr.Name == "buildingType"
                    && body.Instructions[i + 2].OpCode == OpCodes.Bne_Un)
                {
                    bneToElse = body.Instructions[i + 2];
                    break;
                }
            }
            if (bneToElse == null || bneToElse.Operand is not Instruction elseEntry)
                throw new InvalidOperationException("BuildingMain.destroyRPC: buildingType != Turret else branch not found");

            var c1 = il.Create(OpCodes.Ldarg_0);
            var c2 = il.Create(OpCodes.Callvirt, playCastleCollapse);
            il.InsertBefore(elseEntry, c1);
            il.InsertBefore(elseEntry, c2);
            bneToElse.Operand = c1;
        });
    }

    // =========================================================================
    // 9. Faz 4 Gates (EASE-CARBON-SETTLE + GateChainSeal) & BuildingPlace Ash Vortex
    // =========================================================================

    private static void PatchTurretGateKineticAndSeal(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var tgType = FwwPatches.FindType(module, "TurretGate");
        var stateField = FwwPatches.FindField(tgType, "state");

        // 1. TurretGate.setVectors(float timer): t = Mathf.Clamp01(timer); u = 1f - t; timer = 1f - u*u*u;
        var setVectors = FwwPatches.FindMethod(tgType, "setVectors", p => p.Count == 1);
        EditBody(setVectors, (body, il) =>
        {
            body.InitLocals = true;
            var locU = new VariableDefinition(module.TypeSystem.Single);
            body.Variables.Add(locU);
            var first = body.Instructions[0];
            var seq = new Instruction[]
            {
                il.Create(OpCodes.Ldc_R4, 1.0f),
                il.Create(OpCodes.Ldarg_1),
                il.Create(OpCodes.Call, vrefs.MathfClamp01),
                il.Create(OpCodes.Sub),
                il.Create(OpCodes.Stloc, locU),

                il.Create(OpCodes.Ldc_R4, 1.0f),
                il.Create(OpCodes.Ldloc, locU),
                il.Create(OpCodes.Ldloc, locU),
                il.Create(OpCodes.Mul),
                il.Create(OpCodes.Ldloc, locU),
                il.Create(OpCodes.Mul),
                il.Create(OpCodes.Sub),
                il.Create(OpCodes.Starg_S, setVectors.Parameters[0]),
            };
            foreach (var ins in seq)
                il.InsertBefore(first, ins);
        });

        // 2. TurretGate.updateEclipseGateSeal()
        // TurretGateState: Opened = 0, Closed = 1, Opening = 2, Closing = 3
        var updateSeal = new MethodDefinition(
            "updateEclipseGateSeal",
            MethodAttributes.Public | MethodAttributes.Virtual | MethodAttributes.NewSlot | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        {
            var body = new MethodBody(updateSeal) { InitLocals = true };
            var locSelfTr = new VariableDefinition(vrefs.TransformType);
            var locSealTr = new VariableDefinition(vrefs.TransformType);
            var locState = new VariableDefinition(module.TypeSystem.Int32);
            var locPrefab = new VariableDefinition(vrefs.GameObjectType);
            var locGo = new VariableDefinition(vrefs.GameObjectType);
            var locPos = new VariableDefinition(vrefs.Vector3Type);
            var locMr = new VariableDefinition(vrefs.MeshRendererType);
            var locMat = new VariableDefinition(vrefs.MaterialType);
            body.Variables.Add(locSelfTr);
            body.Variables.Add(locSealTr);
            body.Variables.Add(locState);
            body.Variables.Add(locPrefab);
            body.Variables.Add(locGo);
            body.Variables.Add(locPos);
            body.Variables.Add(locMr);
            body.Variables.Add(locMat);

            var il = body.GetILProcessor();
            var lblRet = il.Create(OpCodes.Ret);
            var lblShowSeal = il.Create(OpCodes.Nop);
            var lblHaveSeal = il.Create(OpCodes.Nop);
            var lblAnimateSeal = il.Create(OpCodes.Nop);

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Call, vrefs.ComponentGetTransform));
            il.Append(il.Create(OpCodes.Stloc, locSelfTr));
            il.Append(il.Create(OpCodes.Ldloc, locSelfTr));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldloc, locSelfTr));
            il.Append(il.Create(OpCodes.Ldstr, "EclipseGateSeal"));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformFind));
            il.Append(il.Create(OpCodes.Stloc, locSealTr));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, stateField));
            il.Append(il.Create(OpCodes.Stloc, locState));

            // Closed == 1, Closing == 3 -> show seal; Opened == 0, Opening == 2 -> hide seal
            il.Append(il.Create(OpCodes.Ldloc, locState));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Beq, lblShowSeal));
            il.Append(il.Create(OpCodes.Ldloc, locState));
            il.Append(il.Create(OpCodes.Ldc_I4_3));
            il.Append(il.Create(OpCodes.Beq, lblShowSeal));

            // Hide when Opening / Opened
            il.Append(il.Create(OpCodes.Ldloc, locSealTr));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));
            il.Append(il.Create(OpCodes.Ldloc, locSealTr));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetGameObject));
            il.Append(il.Create(OpCodes.Ldc_I4_0));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectSetActive));
            il.Append(il.Create(OpCodes.Br, lblRet));

            // Show when Closed / Closing
            il.Append(lblShowSeal);
            il.Append(il.Create(OpCodes.Ldloc, locSealTr));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brtrue, lblHaveSeal));

            il.Append(il.Create(OpCodes.Ldstr, "Prefabs/Fillings/Circle"));
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locPrefab));
            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectInstantiate1));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locGo));
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldstr, "EclipseGateSeal"));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.UnityObjectSetName));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetTransform));
            il.Append(il.Create(OpCodes.Stloc, locSealTr));

            il.Append(il.Create(OpCodes.Ldloc, locSealTr));
            il.Append(il.Create(OpCodes.Ldloc, locSelfTr));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetParent));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldtoken, vrefs.MeshRendererType));
            il.Append(il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetComponentByType));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MeshRendererType));
            il.Append(il.Create(OpCodes.Stloc, locMr));

            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/GateChainSeal"));
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MaterialType));
            il.Append(il.Create(OpCodes.Stloc, locMat));

            il.Append(il.Create(OpCodes.Ldloc, locMr));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblHaveSeal));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblHaveSeal));
            il.Append(il.Create(OpCodes.Ldloc, locMr));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.RendererSetSharedMaterial));

            il.Append(lblHaveSeal);
            il.Append(il.Create(OpCodes.Ldloc, locSealTr));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetGameObject));
            il.Append(il.Create(OpCodes.Stloc, locGo));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectSetActive));

            il.Append(il.Create(OpCodes.Ldloc, locSelfTr));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformGetPosition));
            il.Append(il.Create(OpCodes.Stloc, locPos));

            il.Append(il.Create(OpCodes.Ldloc, locSealTr));
            il.Append(il.Create(OpCodes.Ldloca_S, locPos));
            il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3XField));
            il.Append(il.Create(OpCodes.Ldloca_S, locPos));
            il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3YField));
            il.Append(il.Create(OpCodes.Ldc_R4, 2.2f));
            il.Append(il.Create(OpCodes.Add));
            il.Append(il.Create(OpCodes.Ldloca_S, locPos));
            il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3ZField));
            il.Append(il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetPosition));

            il.Append(il.Create(OpCodes.Ldloc, locSealTr));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 90.0f, 0.0f, 0.0f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalEulerAngles));

            il.Append(lblAnimateSeal);
            il.Append(il.Create(OpCodes.Ldloc, locSealTr));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 3.4f, 1.0f, 3.4f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.18f));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 2.7f, 1.0f, 2.7f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Call, vrefs.TweenScaleBegin));
            il.Append(il.Create(OpCodes.Pop));

            il.Append(lblRet);
            body.OptimizeMacros();
            updateSeal.Body = body;
            tgType.Methods.Add(updateSeal);
        }

        // Hook start(), open(), and close()
        var startMethod = FwwPatches.FindMethod(tgType, "start", p => p.Count == 0);
        EditBody(startMethod, (body, il) =>
        {
            AppendBeforeFinalReturn(body, il, [
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Callvirt, updateSeal),
            ]);
        });

        var openMethod = FwwPatches.FindMethod(tgType, "open", p => p.Count == 0);
        var closeMethod = FwwPatches.FindMethod(tgType, "close", p => p.Count == 0);
        foreach (var m in new[] { openMethod, closeMethod })
        {
            EditBody(m, (body, il) =>
            {
                var first = body.Instructions[0];
                il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
                il.InsertBefore(first, il.Create(OpCodes.Callvirt, updateSeal));
            });
        }
    }

    private static void PatchBuildingPlaceAshVortex(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var bpType = FwwPatches.FindType(module, "BuildingPlace");
        var appType = FwwPatches.FindType(module, "App");
        var appIsPaused = FwwPatches.FindMethod(appType, "isPaused", p => p.Count == 0);

        // Strictly NotSerialized runtime state so scene/prefab TypeTree remains 100% untouched!
        var vortexTrField = new FieldDefinition(
            "eclipseAshVortexTr",
            FieldAttributes.Private | FieldAttributes.NotSerialized,
            vrefs.TransformType);
        var vortexStartTimeField = new FieldDefinition(
            "eclipseAshVortexStartTime",
            FieldAttributes.Private | FieldAttributes.NotSerialized,
            module.TypeSystem.Single);
        bpType.Fields.Add(vortexTrField);
        bpType.Fields.Add(vortexStartTimeField);

        var spawnVortex = new MethodDefinition(
            "spawnEclipseAshVortex",
            MethodAttributes.Private | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        {
            var body = new MethodBody(spawnVortex) { InitLocals = true };
            var locPrefab = new VariableDefinition(vrefs.GameObjectType);
            var locGo = new VariableDefinition(vrefs.GameObjectType);
            var locTr = new VariableDefinition(vrefs.TransformType);
            var locPos = new VariableDefinition(vrefs.Vector3Type);
            var locMr = new VariableDefinition(vrefs.MeshRendererType);
            var locMat = new VariableDefinition(vrefs.MaterialType);
            body.Variables.Add(locPrefab);
            body.Variables.Add(locGo);
            body.Variables.Add(locTr);
            body.Variables.Add(locPos);
            body.Variables.Add(locMr);
            body.Variables.Add(locMat);

            var il = body.GetILProcessor();
            var lblRet = il.Create(OpCodes.Ret);
            var lblTween = il.Create(OpCodes.Nop);

            il.Append(il.Create(OpCodes.Ldstr, "Prefabs/Fillings/Circle"));
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locPrefab));
            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectInstantiate1));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locGo));
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldstr, "EclipseRebuildAshVortex"));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.UnityObjectSetName));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Call, vrefs.ComponentGetTransform));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformGetPosition));
            il.Append(il.Create(OpCodes.Stloc, locPos));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetTransform));
            il.Append(il.Create(OpCodes.Stloc, locTr));

            il.Append(il.Create(OpCodes.Ldloc, locTr));
            il.Append(il.Create(OpCodes.Ldloca_S, locPos));
            il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3XField));
            il.Append(il.Create(OpCodes.Ldloca_S, locPos));
            il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3YField));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.15f));
            il.Append(il.Create(OpCodes.Add));
            il.Append(il.Create(OpCodes.Ldloca_S, locPos));
            il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3ZField));
            il.Append(il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetPosition));

            il.Append(il.Create(OpCodes.Ldloc, locTr));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 0.0f, 0.0f, 0.0f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalEulerAngles));

            il.Append(il.Create(OpCodes.Ldloc, locTr));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 5.4f, 1.0f, 5.4f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldtoken, vrefs.MeshRendererType));
            il.Append(il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetComponentByType));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MeshRendererType));
            il.Append(il.Create(OpCodes.Stloc, locMr));

            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/RebuildAshVortex"));
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MaterialType));
            il.Append(il.Create(OpCodes.Stloc, locMat));

            il.Append(il.Create(OpCodes.Ldloc, locMr));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblTween));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblTween));
            il.Append(il.Create(OpCodes.Ldloc, locMr));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.RendererSetSharedMaterial));

            il.Append(lblTween);
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldc_R4, 10.0f));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 0.45f, 1.0f, 0.45f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Call, vrefs.TweenScaleBegin));
            il.Append(il.Create(OpCodes.Pop));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldloc, locTr));
            il.Append(il.Create(OpCodes.Stfld, vortexTrField));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Call, vrefs.TimeGetTime));
            il.Append(il.Create(OpCodes.Stfld, vortexStartTimeField));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldc_R4, 10.05f));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectDestroyTimed));

            il.Append(lblRet);
            body.OptimizeMacros();
            spawnVortex.Body = body;
            bpType.Methods.Add(spawnVortex);
        }

        // BuildingPlace.Update(): 10s inward ash vortex spin accelerating 0.45 -> 1.10 rev/s
        var updateMethod = new MethodDefinition(
            "Update",
            MethodAttributes.Public | MethodAttributes.Virtual | MethodAttributes.NewSlot | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        {
            var body = new MethodBody(updateMethod) { InitLocals = true };
            var locTNorm = new VariableDefinition(module.TypeSystem.Single);
            var locRevPerSec = new VariableDefinition(module.TypeSystem.Single);
            body.Variables.Add(locTNorm);
            body.Variables.Add(locRevPerSec);

            var il = body.GetILProcessor();
            var lblRet = il.Create(OpCodes.Ret);

            il.Append(il.Create(OpCodes.Call, appIsPaused));
            il.Append(il.Create(OpCodes.Brtrue, lblRet));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vortexTrField));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            // float tNorm = Mathf.Clamp01((Time.time - this.eclipseAshVortexStartTime) * 0.1f);
            il.Append(il.Create(OpCodes.Call, vrefs.TimeGetTime));
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vortexStartTimeField));
            il.Append(il.Create(OpCodes.Sub));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.1f));
            il.Append(il.Create(OpCodes.Mul));
            il.Append(il.Create(OpCodes.Call, vrefs.MathfClamp01));
            il.Append(il.Create(OpCodes.Stloc, locTNorm));

            // float revPerSec = 0.45f + 0.65f * tNorm;
            il.Append(il.Create(OpCodes.Ldc_R4, 0.45f));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.65f));
            il.Append(il.Create(OpCodes.Ldloc, locTNorm));
            il.Append(il.Create(OpCodes.Mul));
            il.Append(il.Create(OpCodes.Add));
            il.Append(il.Create(OpCodes.Stloc, locRevPerSec));

            // this.eclipseAshVortexTr.Rotate(0.0f, revPerSec * 360.0f * Time.deltaTime, 0.0f);
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vortexTrField));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.0f));
            il.Append(il.Create(OpCodes.Ldloc, locRevPerSec));
            il.Append(il.Create(OpCodes.Ldc_R4, 360.0f));
            il.Append(il.Create(OpCodes.Mul));
            il.Append(il.Create(OpCodes.Call, vrefs.TimeGetDeltaTime));
            il.Append(il.Create(OpCodes.Mul));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.0f));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformRotate3));

            il.Append(lblRet);
            body.OptimizeMacros();
            updateMethod.Body = body;
            bpType.Methods.Add(updateMethod);
        }

        var onDestroy = FwwPatches.FindMethod(bpType, "onDestroy", p => p.Count == 0);
        EditBody(onDestroy, (body, il) =>
        {
            AppendBeforeFinalReturn(body, il, [
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Call, spawnVortex),
            ]);
        });
    }

    // =========================================================================
    // 10. Faz 4 Villages: Saw_Mill Animation Gate + 420ms Corona Capture Pulse
    // =========================================================================

    private static void PatchVillageMainSawmillAndPulse(
        ModuleDefinition module,
        EclipseUnity4Refs vrefs,
        MethodDefinition getEclipseColor)
    {
        var vmType = FwwPatches.FindType(module, "VillageMain");
        var lviType = FwwPatches.FindType(module, "LinkerVillageIcon");
        var pmType = FwwPatches.FindType(module, "PlayerMain");
        var lciType = FwwPatches.FindType(module, "LinkerCastleIcon");

        var vmPlayerIdField = FwwPatches.FindField(vmType, "playerId");
        var vmLinkerField = FwwPatches.FindField(vmType, "linker");
        var vmPlayerMainField = FwwPatches.FindField(vmType, "playerMain");
        var lviIconField = FwwPatches.FindField(lviType, "icon");
        var pmLciField = FwwPatches.FindField(pmType, "linkerCastleIcon");
        var lciUiPointField = FwwPatches.FindField(lciType, "uiPoint");

        // 1. VillageMain.updateEclipseSawmillState(): Stop Saw_Mill Animation on playerId == 0, Play on playerId > 0
        var updateSawmill = new MethodDefinition(
            "updateEclipseSawmillState",
            MethodAttributes.Public | MethodAttributes.Virtual | MethodAttributes.NewSlot | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        {
            var body = new MethodBody(updateSawmill) { InitLocals = true };
            var locComps = new VariableDefinition(new ArrayType(vrefs.ComponentType));
            var locIdx = new VariableDefinition(module.TypeSystem.Int32);
            var locLen = new VariableDefinition(module.TypeSystem.Int32);
            var locAnim = new VariableDefinition(vrefs.AnimationType);
            var locGo = new VariableDefinition(vrefs.GameObjectType);
            var locName = new VariableDefinition(module.TypeSystem.String);
            body.Variables.Add(locComps);
            body.Variables.Add(locIdx);
            body.Variables.Add(locLen);
            body.Variables.Add(locAnim);
            body.Variables.Add(locGo);
            body.Variables.Add(locName);

            var il = body.GetILProcessor();
            var lblRet = il.Create(OpCodes.Ret);
            var lblLoopCond = il.Create(OpCodes.Nop);
            var lblLoopBody = il.Create(OpCodes.Nop);
            var lblMatch = il.Create(OpCodes.Nop);
            var lblPlay = il.Create(OpCodes.Nop);
            var lblNext = il.Create(OpCodes.Nop);

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Call, vrefs.ComponentGetGameObject));
            il.Append(il.Create(OpCodes.Ldtoken, vrefs.AnimationType));
            il.Append(il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetComponentsInChildren2));
            il.Append(il.Create(OpCodes.Stloc, locComps));
            il.Append(il.Create(OpCodes.Ldloc, locComps));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldc_I4_0));
            il.Append(il.Create(OpCodes.Stloc, locIdx));
            il.Append(il.Create(OpCodes.Ldloc, locComps));
            il.Append(il.Create(OpCodes.Ldlen));
            il.Append(il.Create(OpCodes.Conv_I4));
            il.Append(il.Create(OpCodes.Stloc, locLen));
            il.Append(il.Create(OpCodes.Br, lblLoopCond));

            il.Append(lblLoopBody);
            il.Append(il.Create(OpCodes.Ldloc, locComps));
            il.Append(il.Create(OpCodes.Ldloc, locIdx));
            il.Append(il.Create(OpCodes.Ldelem_Ref));
            il.Append(il.Create(OpCodes.Isinst, vrefs.AnimationType));
            il.Append(il.Create(OpCodes.Stloc, locAnim));
            il.Append(il.Create(OpCodes.Ldloc, locAnim));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblNext));

            il.Append(il.Create(OpCodes.Ldloc, locAnim));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetGameObject));
            il.Append(il.Create(OpCodes.Stloc, locGo));
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblNext));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.UnityObjectGetName));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.StringToLowerInvariant));
            il.Append(il.Create(OpCodes.Stloc, locName));

            il.Append(il.Create(OpCodes.Ldloc, locName));
            il.Append(il.Create(OpCodes.Ldstr, "saw_mill"));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.StringContains1));
            il.Append(il.Create(OpCodes.Brtrue, lblMatch));

            il.Append(il.Create(OpCodes.Ldloc, locName));
            il.Append(il.Create(OpCodes.Ldstr, "sawmill"));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.StringContains1));
            il.Append(il.Create(OpCodes.Brfalse, lblNext));

            il.Append(lblMatch);
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vmPlayerIdField));
            il.Append(il.Create(OpCodes.Ldc_I4_0));
            il.Append(il.Create(OpCodes.Bgt, lblPlay));

            il.Append(il.Create(OpCodes.Ldloc, locAnim));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.AnimationStop0));
            il.Append(il.Create(OpCodes.Br, lblNext));

            il.Append(lblPlay);
            il.Append(il.Create(OpCodes.Ldloc, locAnim));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.AnimationPlay0));
            il.Append(il.Create(OpCodes.Pop)); // Animation.Play() returns bool!

            il.Append(lblNext);
            il.Append(il.Create(OpCodes.Ldloc, locIdx));
            il.Append(il.Create(OpCodes.Ldc_I4_1));
            il.Append(il.Create(OpCodes.Add));
            il.Append(il.Create(OpCodes.Stloc, locIdx));

            il.Append(lblLoopCond);
            il.Append(il.Create(OpCodes.Ldloc, locIdx));
            il.Append(il.Create(OpCodes.Ldloc, locLen));
            il.Append(il.Create(OpCodes.Blt, lblLoopBody));

            il.Append(lblRet);
            body.OptimizeMacros();
            updateSawmill.Body = body;
            vmType.Methods.Add(updateSawmill);
        }

        // 2. VillageMain.playEclipseCapturePulse(): single 420ms (0.42f) corona pulse on linker badge & minimap dot
        var playCapturePulse = new MethodDefinition(
            "playEclipseCapturePulse",
            MethodAttributes.Public | MethodAttributes.Virtual | MethodAttributes.NewSlot | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        {
            var body = new MethodBody(playCapturePulse) { InitLocals = true };
            var locCol = new VariableDefinition(vrefs.ColorType);
            body.Variables.Add(locCol);

            var il = body.GetILProcessor();
            var lblRet = il.Create(OpCodes.Ret);
            var lblCheckMinimap = il.Create(OpCodes.Nop);

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vmPlayerIdField));
            il.Append(il.Create(OpCodes.Ldc_I4_0));
            il.Append(il.Create(OpCodes.Ble, lblRet));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vmPlayerIdField));
            il.Append(il.Create(OpCodes.Call, getEclipseColor));
            il.Append(il.Create(OpCodes.Stloc, locCol));

            // Pulse 1: linker (LinkerVillageIcon) 420ms scale 1.36 -> 1.0 + icon corona tint sweep
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vmLinkerField));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblCheckMinimap));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vmLinkerField));
            il.Append(il.Create(OpCodes.Call, vrefs.ComponentGetTransform));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 1.36f, 1.36f, 1.0f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vmLinkerField));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetGameObject));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.42f));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 1.0f, 1.0f, 1.0f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Call, vrefs.TweenScaleBegin));
            il.Append(il.Create(OpCodes.Pop));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vmLinkerField));
            il.Append(il.Create(OpCodes.Ldfld, lviIconField));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblCheckMinimap));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vmLinkerField));
            il.Append(il.Create(OpCodes.Ldfld, lviIconField));
            il.Append(il.Create(OpCodes.Ldloc, locCol));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.UIWidgetSetColor));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vmLinkerField));
            il.Append(il.Create(OpCodes.Ldfld, lviIconField));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetGameObject));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.42f));
            foreach (var ins in EmitNewColor(il, vrefs.ColorCtor4, 1.0f, 1.0f, 1.0f, 1.0f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Call, vrefs.TweenColorBegin));
            il.Append(il.Create(OpCodes.Pop));

            // Pulse 2: Minimap point (playerMain.linkerCastleIcon.uiPoint) 420ms corona flash -> faction color
            il.Append(lblCheckMinimap);
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vmPlayerMainField));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vmPlayerMainField));
            il.Append(il.Create(OpCodes.Ldfld, pmLciField));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vmPlayerMainField));
            il.Append(il.Create(OpCodes.Ldfld, pmLciField));
            il.Append(il.Create(OpCodes.Ldfld, lciUiPointField));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vmPlayerMainField));
            il.Append(il.Create(OpCodes.Ldfld, pmLciField));
            il.Append(il.Create(OpCodes.Ldfld, lciUiPointField));
            foreach (var ins in EmitNewColor(il, vrefs.ColorCtor4, 1.0f, 0.9882353f, 0.9098039f, 1.0f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Callvirt, vrefs.UIWidgetSetColor));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, vmPlayerMainField));
            il.Append(il.Create(OpCodes.Ldfld, pmLciField));
            il.Append(il.Create(OpCodes.Ldfld, lciUiPointField));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetGameObject));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.42f));
            il.Append(il.Create(OpCodes.Ldloc, locCol));
            il.Append(il.Create(OpCodes.Call, vrefs.TweenColorBegin));
            il.Append(il.Create(OpCodes.Pop));

            il.Append(lblRet);
            body.OptimizeMacros();
            playCapturePulse.Body = body;
            vmType.Methods.Add(playCapturePulse);
        }

        // Hook VillageMain.OnLateLoad -> append updateEclipseSawmillState()
        var onLateLoad = FwwPatches.FindMethod(vmType, "OnLateLoad", p => p.Count == 0);
        EditBody(onLateLoad, (body, il) =>
        {
            AppendBeforeFinalReturn(body, il, [
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Callvirt, updateSawmill),
            ]);
        });

        // Hook VillageMain.setCatchedRPC(int) -> call playEclipseCapturePulse() inside `type != Castle` + updateEclipseSawmillState() at end
        var setCatchedRpc = FwwPatches.FindMethod(vmType, "setCatchedRPC", p => p.Count == 1);
        EditBody(setCatchedRpc, (body, il) =>
        {
            var setColorCall = body.Instructions.FirstOrDefault(
                ins => (ins.OpCode == OpCodes.Call || ins.OpCode == OpCodes.Callvirt)
                    && ins.Operand is MethodReference mr && mr.Name == "setColor" && mr.DeclaringType.Name == "LinkerVillageCatch")
                ?? throw new InvalidOperationException("VillageMain.setCatchedRPC: linkerPoint.setColor call not found");

            var c1 = il.Create(OpCodes.Ldarg_0);
            var c2 = il.Create(OpCodes.Callvirt, playCapturePulse);
            il.InsertAfter(setColorCall, c1);
            il.InsertAfter(c1, c2);

            AppendBeforeFinalReturn(body, il, [
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Callvirt, updateSawmill),
            ]);
        });
    }

    // =========================================================================
    // 11. Faz 4 Trebuchet: reload() 0.52s Charge Halo & hit() 0.38s Release Flash
    //     (NOTE: Trebuchet.fire is VANILLA_GUARD_US — 0 bytes touched!)
    // =========================================================================

    private static void PatchTrebuchetReloadAndHit(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var trebType = FwwPatches.FindType(module, "Trebuchet");
        var bulletPtField = FwwPatches.FindField(trebType, "bulletPoint");
        var playerIdField = FwwPatches.FindField(trebType, "playerId");
        var targetVecField = FwwPatches.FindField(trebType, "targetVector");

        // 1. Trebuchet.spawnEclipseChargeHalo(): under bulletPoint, 0.52f 1.00x -> 1.50x Circle + CastleHearthP1/P2, Destroy 0.65f
        var spawnCharge = new MethodDefinition(
            "spawnEclipseChargeHalo",
            MethodAttributes.Private | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        {
            var body = new MethodBody(spawnCharge) { InitLocals = true };
            var locBp = new VariableDefinition(vrefs.TransformType);
            var locPrefab = new VariableDefinition(vrefs.GameObjectType);
            var locGo = new VariableDefinition(vrefs.GameObjectType);
            var locTr = new VariableDefinition(vrefs.TransformType);
            var locMr = new VariableDefinition(vrefs.MeshRendererType);
            var locMat = new VariableDefinition(vrefs.MaterialType);
            body.Variables.Add(locBp);
            body.Variables.Add(locPrefab);
            body.Variables.Add(locGo);
            body.Variables.Add(locTr);
            body.Variables.Add(locMr);
            body.Variables.Add(locMat);

            var il = body.GetILProcessor();
            var lblRet = il.Create(OpCodes.Ret);
            var lblP1 = il.Create(OpCodes.Nop);
            var lblLoadMat = il.Create(OpCodes.Nop);
            var lblTween = il.Create(OpCodes.Nop);

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, bulletPtField));
            il.Append(il.Create(OpCodes.Stloc, locBp));
            il.Append(il.Create(OpCodes.Ldloc, locBp));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldstr, "Prefabs/Fillings/Circle"));
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locPrefab));
            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectInstantiate1));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locGo));
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldstr, "EclipseTrebuchetCharge"));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.UnityObjectSetName));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetTransform));
            il.Append(il.Create(OpCodes.Stloc, locTr));

            il.Append(il.Create(OpCodes.Ldloc, locTr));
            il.Append(il.Create(OpCodes.Ldloc, locBp));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetParent));

            il.Append(il.Create(OpCodes.Ldloc, locTr));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 0.0f, 0.0f, 0.0f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalPosition));

            il.Append(il.Create(OpCodes.Ldloc, locTr));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 0.0f, 0.0f, 0.0f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalEulerAngles));

            il.Append(il.Create(OpCodes.Ldloc, locTr));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 1.0f, 1.0f, 1.0f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldtoken, vrefs.MeshRendererType));
            il.Append(il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetComponentByType));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MeshRendererType));
            il.Append(il.Create(OpCodes.Stloc, locMr));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, playerIdField));
            il.Append(il.Create(OpCodes.Ldc_I4_2));
            il.Append(il.Create(OpCodes.Bne_Un, lblP1));
            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/CastleHearthP2"));
            il.Append(il.Create(OpCodes.Br, lblLoadMat));
            il.Append(lblP1);
            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/CastleHearthP1"));
            il.Append(lblLoadMat);
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MaterialType));
            il.Append(il.Create(OpCodes.Stloc, locMat));

            il.Append(il.Create(OpCodes.Ldloc, locMr));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblTween));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblTween));
            il.Append(il.Create(OpCodes.Ldloc, locMr));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.RendererSetSharedMaterial));

            il.Append(lblTween);
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.52f));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 1.5f, 1.0f, 1.5f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Call, vrefs.TweenScaleBegin));
            il.Append(il.Create(OpCodes.Pop));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.65f));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectDestroyTimed));

            il.Append(lblRet);
            body.OptimizeMacros();
            spawnCharge.Body = body;
            trebType.Methods.Add(spawnCharge);
        }

        // 2. Trebuchet.spawnEclipseReleaseFlash(): 0.38f directional ember flash at bulletPoint toward targetVector
        var spawnFlash = new MethodDefinition(
            "spawnEclipseReleaseFlash",
            MethodAttributes.Private | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        {
            var body = new MethodBody(spawnFlash) { InitLocals = true };
            var locBp = new VariableDefinition(vrefs.TransformType);
            var locPrefab = new VariableDefinition(vrefs.GameObjectType);
            var locGo = new VariableDefinition(vrefs.GameObjectType);
            var locTr = new VariableDefinition(vrefs.TransformType);
            var locMr = new VariableDefinition(vrefs.MeshRendererType);
            var locMat = new VariableDefinition(vrefs.MaterialType);
            body.Variables.Add(locBp);
            body.Variables.Add(locPrefab);
            body.Variables.Add(locGo);
            body.Variables.Add(locTr);
            body.Variables.Add(locMr);
            body.Variables.Add(locMat);

            var il = body.GetILProcessor();
            var lblRet = il.Create(OpCodes.Ret);
            var lblP1 = il.Create(OpCodes.Nop);
            var lblLoadMat = il.Create(OpCodes.Nop);
            var lblTween = il.Create(OpCodes.Nop);

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, bulletPtField));
            il.Append(il.Create(OpCodes.Stloc, locBp));
            il.Append(il.Create(OpCodes.Ldloc, locBp));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldstr, "Prefabs/Fillings/Circle"));
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locPrefab));
            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectInstantiate1));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locGo));
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldstr, "EclipseTrebuchetReleaseFlash"));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.UnityObjectSetName));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetTransform));
            il.Append(il.Create(OpCodes.Stloc, locTr));

            il.Append(il.Create(OpCodes.Ldloc, locTr));
            il.Append(il.Create(OpCodes.Ldloc, locBp));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformGetPosition));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetPosition));

            il.Append(il.Create(OpCodes.Ldloc, locTr));
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, targetVecField));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformLookAtVec3));

            il.Append(il.Create(OpCodes.Ldloc, locTr));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 1.15f, 1.0f, 1.85f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldtoken, vrefs.MeshRendererType));
            il.Append(il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetComponentByType));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MeshRendererType));
            il.Append(il.Create(OpCodes.Stloc, locMr));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldfld, playerIdField));
            il.Append(il.Create(OpCodes.Ldc_I4_2));
            il.Append(il.Create(OpCodes.Bne_Un, lblP1));
            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/CastleHearthP2"));
            il.Append(il.Create(OpCodes.Br, lblLoadMat));
            il.Append(lblP1);
            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/CastleHearthP1"));
            il.Append(lblLoadMat);
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MaterialType));
            il.Append(il.Create(OpCodes.Stloc, locMat));

            il.Append(il.Create(OpCodes.Ldloc, locMr));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblTween));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblTween));
            il.Append(il.Create(OpCodes.Ldloc, locMr));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.RendererSetSharedMaterial));

            il.Append(lblTween);
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.38f));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 2.4f, 1.0f, 4.2f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Call, vrefs.TweenScaleBegin));
            il.Append(il.Create(OpCodes.Pop));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.38f));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectDestroyTimed));

            il.Append(lblRet);
            body.OptimizeMacros();
            spawnFlash.Body = body;
            trebType.Methods.Add(spawnFlash);
        }

        var reloadMethod = FwwPatches.FindMethod(trebType, "reload", p => p.Count == 0);
        EditBody(reloadMethod, (body, il) =>
        {
            AppendBeforeFinalReturn(body, il, [
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Call, spawnCharge),
            ]);
        });

        var hitMethod = FwwPatches.FindMethod(trebType, "hit", p => p.Count == 0);
        EditBody(hitMethod, (body, il) =>
        {
            AppendBeforeFinalReturn(body, il, [
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Call, spawnFlash),
            ]);
        });
    }

    // =========================================================================
    // 12. Faz 4 SpecialEffect.Play: Faction Color + 3.5s EclipseCrownMat Seal (index == 2)
    // =========================================================================

    private static void PatchSpecialEffectPlay(
        ModuleDefinition module,
        EclipseUnity4Refs vrefs,
        MethodDefinition getEclipseColor)
    {
        var seType = FwwPatches.FindType(module, "SpecialEffect");
        var particleField = FwwPatches.FindField(seType, "particle");

        var crownMatP1Field = new FieldDefinition("eclipseCrownMatP1", FieldAttributes.Private | FieldAttributes.Static, vrefs.MaterialType);
        var crownMatP2Field = new FieldDefinition("eclipseCrownMatP2", FieldAttributes.Private | FieldAttributes.Static, vrefs.MaterialType);
        seType.Fields.Add(crownMatP1Field);
        seType.Fields.Add(crownMatP2Field);

        var spawnCrown = new MethodDefinition(
            "spawnEclipseCrownSeal",
            MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig,
            module.TypeSystem.Void);
        spawnCrown.Parameters.Add(new ParameterDefinition("position", ParameterAttributes.None, vrefs.Vector3Type));
        spawnCrown.Parameters.Add(new ParameterDefinition("playerId", ParameterAttributes.None, module.TypeSystem.Int32));
        {
            var body = new MethodBody(spawnCrown) { InitLocals = true };
            var locPrefab = new VariableDefinition(vrefs.GameObjectType);
            var locGo = new VariableDefinition(vrefs.GameObjectType);
            var locTr = new VariableDefinition(vrefs.TransformType);
            var locMr = new VariableDefinition(vrefs.MeshRendererType);
            var locMat = new VariableDefinition(vrefs.MaterialType);
            body.Variables.Add(locPrefab);
            body.Variables.Add(locGo);
            body.Variables.Add(locTr);
            body.Variables.Add(locMr);
            body.Variables.Add(locMat);

            var il = body.GetILProcessor();
            var lblRet = il.Create(OpCodes.Ret);
            var lblBranchP1 = il.Create(OpCodes.Nop);
            var lblAssignMr = il.Create(OpCodes.Nop);
            var lblTween = il.Create(OpCodes.Nop);

            il.Append(il.Create(OpCodes.Ldstr, "Prefabs/Fillings/Circle"));
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locPrefab));
            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldloc, locPrefab));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectInstantiate1));
            il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
            il.Append(il.Create(OpCodes.Stloc, locGo));
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblRet));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldstr, "EclipseCrownSeal"));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.UnityObjectSetName));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetTransform));
            il.Append(il.Create(OpCodes.Stloc, locTr));

            // position + (0, 16f, 0), localEulerAngles = (60f, 0f, 0f), scale = 7.5 -> 9.5 in 3.5s, Destroy 3.55f
            il.Append(il.Create(OpCodes.Ldloc, locTr));
            il.Append(il.Create(OpCodes.Ldarga_S, spawnCrown.Parameters[0]));
            il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3XField));
            il.Append(il.Create(OpCodes.Ldarga_S, spawnCrown.Parameters[0]));
            il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3YField));
            il.Append(il.Create(OpCodes.Ldc_R4, 16.0f));
            il.Append(il.Create(OpCodes.Add));
            il.Append(il.Create(OpCodes.Ldarga_S, spawnCrown.Parameters[0]));
            il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3ZField));
            il.Append(il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetPosition));

            il.Append(il.Create(OpCodes.Ldloc, locTr));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 60.0f, 0.0f, 0.0f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalEulerAngles));

            il.Append(il.Create(OpCodes.Ldloc, locTr));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 7.5f, 1.0f, 7.5f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldtoken, vrefs.MeshRendererType));
            il.Append(il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetComponentByType));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MeshRendererType));
            il.Append(il.Create(OpCodes.Stloc, locMr));
            il.Append(il.Create(OpCodes.Ldloc, locMr));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblTween));

            // Directly load pre-baked EclipseCrownMatP2 (playerId == 2) vs EclipseCrownMat (playerId != 2)
            il.Append(il.Create(OpCodes.Ldarg_1));
            il.Append(il.Create(OpCodes.Ldc_I4_2));
            il.Append(il.Create(OpCodes.Bne_Un, lblBranchP1));

            il.Append(il.Create(OpCodes.Ldsfld, crownMatP2Field));
            il.Append(il.Create(OpCodes.Stloc, locMat));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brtrue, lblAssignMr));

            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/EclipseCrownMatP2"));
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MaterialType));
            il.Append(il.Create(OpCodes.Stloc, locMat));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Stsfld, crownMatP2Field));
            il.Append(il.Create(OpCodes.Br, lblAssignMr));

            il.Append(lblBranchP1);
            il.Append(il.Create(OpCodes.Ldsfld, crownMatP1Field));
            il.Append(il.Create(OpCodes.Stloc, locMat));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brtrue, lblAssignMr));

            il.Append(il.Create(OpCodes.Ldstr, "Materials/Buildings/EclipseCrownMat"));
            il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
            il.Append(il.Create(OpCodes.Isinst, vrefs.MaterialType));
            il.Append(il.Create(OpCodes.Stloc, locMat));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Stsfld, crownMatP1Field));

            il.Append(lblAssignMr);
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
            il.Append(il.Create(OpCodes.Brfalse, lblTween));
            il.Append(il.Create(OpCodes.Ldloc, locMr));
            il.Append(il.Create(OpCodes.Ldloc, locMat));
            il.Append(il.Create(OpCodes.Callvirt, vrefs.RendererSetSharedMaterial));

            il.Append(lblTween);
            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldc_R4, 3.5f));
            foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 9.5f, 1.0f, 9.5f))
                il.Append(ins);
            il.Append(il.Create(OpCodes.Call, vrefs.TweenScaleBegin));
            il.Append(il.Create(OpCodes.Pop));

            il.Append(il.Create(OpCodes.Ldloc, locGo));
            il.Append(il.Create(OpCodes.Ldc_R4, 3.55f));
            il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectDestroyTimed));

            il.Append(lblRet);
            body.OptimizeMacros();
            spawnCrown.Body = body;
            seType.Methods.Add(spawnCrown);
        }

        var playMethod = FwwPatches.FindMethod(seType, "Play", p => p.Count == 4);
        EditBody(playMethod, (body, il) =>
        {
            // 1) Before `particle.Play()`, set `particle.startColor = Players.getEclipseColor(playerId)`
            var psPlayCall = body.Instructions.FirstOrDefault(
                ins => (ins.OpCode == OpCodes.Call || ins.OpCode == OpCodes.Callvirt)
                    && ins.Operand is MethodReference mr && mr.Name == "Play" && mr.DeclaringType.Name == "ParticleSystem")
                ?? throw new InvalidOperationException("SpecialEffect.Play: particle.Play() call not found");
            var anchorPlay = psPlayCall.Previous!.Previous!; // ldarg.0; ldfld particle; callvirt Play
            il.InsertBefore(anchorPlay, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(anchorPlay, il.Create(OpCodes.Ldfld, particleField));
            il.InsertBefore(anchorPlay, il.Create(OpCodes.Ldarg_S, playMethod.Parameters[3])); // playerId
            il.InsertBefore(anchorPlay, il.Create(OpCodes.Call, getEclipseColor));
            il.InsertBefore(anchorPlay, il.Create(OpCodes.Callvirt, vrefs.ParticleSystemSetStartColor));

            // 2) At end: if (index == 2) spawnEclipseCrownSeal(position, playerId)
            var lblSkipCrown = il.Create(OpCodes.Nop);
            AppendBeforeFinalReturn(body, il, [
                il.Create(OpCodes.Ldarg_3), // index
                il.Create(OpCodes.Ldc_I4_2),
                il.Create(OpCodes.Bne_Un, lblSkipCrown),
                il.Create(OpCodes.Ldarg_2), // position
                il.Create(OpCodes.Ldarg_S, playMethod.Parameters[3]), // playerId
                il.Create(OpCodes.Call, spawnCrown),
                lblSkipCrown,
            ]);
        });
    }

    // =========================================================================
    // 13. Faz 4 UnitAura (EclipseAuraQuad + 18 deg/s Damage Rotation) & UnitSpecial.showSpecial
    // =========================================================================

    private static void PatchUnitAuraVisuals(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var uaType = FwwPatches.FindType(module, "UnitAura");
        var umType = FwwPatches.FindType(module, "UnitMain");
        var appType = FwwPatches.FindType(module, "App");
        var appIsPaused = FwwPatches.FindMethod(appType, "isPaused", p => p.Count == 0);
        var trField = FwwPatches.FindField(uaType, "tr");
        var unitMainField = FwwPatches.FindField(uaType, "unitMain");
        var typeField = FwwPatches.FindField(uaType, "type");
        var radiusField = FwwPatches.FindField(uaType, "radius");
        var umPlayerIdField = FwwPatches.FindField(umType, "playerId");

        // Strictly NotSerialized runtime cache fields so scene/prefab TypeTree remains 100% untouched!
        var auraQuadTrField = new FieldDefinition(
            "eclipseAuraQuadTr",
            FieldAttributes.Private | FieldAttributes.NotSerialized,
            vrefs.TransformType);
        var lastPlayerIdField = new FieldDefinition(
            "eclipseLastPlayerId",
            FieldAttributes.Private | FieldAttributes.NotSerialized,
            module.TypeSystem.Int32);
        uaType.Fields.Add(auraQuadTrField);
        uaType.Fields.Add(lastPlayerIdField);

        // 1. UnitAura.init(): create/reuse cached EclipseAuraQuad + route enemy (playerId == 2) P2 Crimson Magma mats
        var initMethod = FwwPatches.FindMethod(uaType, "init", p => p.Count == 0);
        EditBody(initMethod, (body, il) =>
        {
            body.InitLocals = true;
            var locSelfTr = new VariableDefinition(vrefs.TransformType);
            var locQuadTr = new VariableDefinition(vrefs.TransformType);
            var locPrefab = new VariableDefinition(vrefs.GameObjectType);
            var locGo = new VariableDefinition(vrefs.GameObjectType);
            var locDiam = new VariableDefinition(module.TypeSystem.Single);
            var locOwnerPid = new VariableDefinition(module.TypeSystem.Int32);
            var locP1Path = new VariableDefinition(module.TypeSystem.String);
            var locP2Path = new VariableDefinition(module.TypeSystem.String);
            var locMr = new VariableDefinition(vrefs.MeshRendererType);
            var locMat = new VariableDefinition(vrefs.MaterialType);
            body.Variables.Add(locSelfTr);
            body.Variables.Add(locQuadTr);
            body.Variables.Add(locPrefab);
            body.Variables.Add(locGo);
            body.Variables.Add(locDiam);
            body.Variables.Add(locOwnerPid);
            body.Variables.Add(locP1Path);
            body.Variables.Add(locP2Path);
            body.Variables.Add(locMr);
            body.Variables.Add(locMat);

            var lblSkipAll = il.Create(OpCodes.Nop);
            var lblHaveQuad = il.Create(OpCodes.Nop);
            var lblCacheQuad = il.Create(OpCodes.Nop);
            var lblDefaultOwner = il.Create(OpCodes.Nop);
            var lblStoreOwner = il.Create(OpCodes.Nop);
            var lblP1CheckDamage = il.Create(OpCodes.Nop);
            var lblP1Shield = il.Create(OpCodes.Nop);
            var lblCheckOwnerP2 = il.Create(OpCodes.Nop);
            var lblP2CheckDamage = il.Create(OpCodes.Nop);
            var lblP2Shield = il.Create(OpCodes.Nop);
            var lblLoadP2Mat = il.Create(OpCodes.Nop);
            var lblFallbackP1 = il.Create(OpCodes.Nop);
            var lblApplyMr = il.Create(OpCodes.Nop);

            var seq = new List<Instruction>
            {
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, trField),
                il.Create(OpCodes.Stloc, locSelfTr),
                il.Create(OpCodes.Ldloc, locSelfTr),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brfalse, lblSkipAll),

                // Fast cached Transform check before Find / Instantiate
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, auraQuadTrField),
                il.Create(OpCodes.Stloc, locQuadTr),
                il.Create(OpCodes.Ldloc, locQuadTr),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brtrue, lblHaveQuad),

                il.Create(OpCodes.Ldloc, locSelfTr),
                il.Create(OpCodes.Ldstr, "EclipseAuraQuad"),
                il.Create(OpCodes.Callvirt, vrefs.TransformFind),
                il.Create(OpCodes.Stloc, locQuadTr),
                il.Create(OpCodes.Ldloc, locQuadTr),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brtrue, lblCacheQuad),

                il.Create(OpCodes.Ldstr, "Prefabs/Fillings/Circle"),
                il.Create(OpCodes.Call, vrefs.ResourcesLoadString),
                il.Create(OpCodes.Isinst, vrefs.GameObjectType),
                il.Create(OpCodes.Stloc, locPrefab),
                il.Create(OpCodes.Ldloc, locPrefab),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brfalse, lblSkipAll),

                il.Create(OpCodes.Ldloc, locPrefab),
                il.Create(OpCodes.Call, vrefs.UnityObjectInstantiate1),
                il.Create(OpCodes.Isinst, vrefs.GameObjectType),
                il.Create(OpCodes.Stloc, locGo),
                il.Create(OpCodes.Ldloc, locGo),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brfalse, lblSkipAll),

                il.Create(OpCodes.Ldloc, locGo),
                il.Create(OpCodes.Ldstr, "EclipseAuraQuad"),
                il.Create(OpCodes.Callvirt, vrefs.UnityObjectSetName),

                il.Create(OpCodes.Ldloc, locGo),
                il.Create(OpCodes.Callvirt, vrefs.GameObjectGetTransform),
                il.Create(OpCodes.Stloc, locQuadTr),

                il.Create(OpCodes.Ldloc, locQuadTr),
                il.Create(OpCodes.Ldloc, locSelfTr),
                il.Create(OpCodes.Callvirt, vrefs.TransformSetParent),

                il.Create(OpCodes.Ldloc, locQuadTr),
            };
            seq.AddRange(EmitNewVec3(il, vrefs.Vector3Ctor3, 0.0f, 0.0f, 0.0f));
            seq.Add(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalEulerAngles));

            seq.Add(lblCacheQuad);
            seq.Add(il.Create(OpCodes.Ldarg_0));
            seq.Add(il.Create(OpCodes.Ldloc, locQuadTr));
            seq.Add(il.Create(OpCodes.Stfld, auraQuadTrField));

            seq.Add(lblHaveQuad);
            seq.Add(il.Create(OpCodes.Ldloc, locQuadTr));
            seq.AddRange(EmitNewVec3(il, vrefs.Vector3Ctor3, 0.0f, 0.14f, 0.0f));
            seq.Add(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalPosition));

            // d = Mathf.Max(2.2f, this.radius * 0.45f)
            seq.AddRange([
                il.Create(OpCodes.Ldc_R4, 2.2f),
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, radiusField),
                il.Create(OpCodes.Ldc_R4, 0.45f),
                il.Create(OpCodes.Mul),
                il.Create(OpCodes.Call, vrefs.MathfMaxFloat),
                il.Create(OpCodes.Stloc, locDiam),

                il.Create(OpCodes.Ldloc, locQuadTr),
                il.Create(OpCodes.Ldloc, locDiam),
                il.Create(OpCodes.Ldc_R4, 1.0f),
                il.Create(OpCodes.Ldloc, locDiam),
                il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3),
                il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale),

                // int ownerPid = (this.unitMain != null) ? this.unitMain.playerId : 1;
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, unitMainField),
                il.Create(OpCodes.Ldnull),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpEquality),
                il.Create(OpCodes.Brtrue, lblDefaultOwner),
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, unitMainField),
                il.Create(OpCodes.Ldfld, umPlayerIdField),
                il.Create(OpCodes.Br, lblStoreOwner),
                lblDefaultOwner,
                il.Create(OpCodes.Ldc_I4_1),
                lblStoreOwner,
                il.Create(OpCodes.Stloc, locOwnerPid),

                // this.eclipseLastPlayerId = ownerPid;
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldloc, locOwnerPid),
                il.Create(OpCodes.Stfld, lastPlayerIdField),

                // Select P1 base material path
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, typeField),
                il.Create(OpCodes.Ldstr, "Speed"),
                il.Create(OpCodes.Call, vrefs.StringOpEquality),
                il.Create(OpCodes.Brfalse, lblP1CheckDamage),
                il.Create(OpCodes.Ldstr, "Materials/Units/AuraSpeedMat"),
                il.Create(OpCodes.Stloc, locP1Path),
                il.Create(OpCodes.Br, lblCheckOwnerP2),

                lblP1CheckDamage,
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, typeField),
                il.Create(OpCodes.Ldstr, "Damage"),
                il.Create(OpCodes.Call, vrefs.StringOpEquality),
                il.Create(OpCodes.Brfalse, lblP1Shield),
                il.Create(OpCodes.Ldstr, "Materials/Units/AuraDamageMat"),
                il.Create(OpCodes.Stloc, locP1Path),
                il.Create(OpCodes.Br, lblCheckOwnerP2),

                lblP1Shield,
                il.Create(OpCodes.Ldstr, "Materials/Units/AuraShieldMat"),
                il.Create(OpCodes.Stloc, locP1Path),

                // If ownerPid == 2, load P2 Crimson Magma variant first, with safe fallback to P1 path
                lblCheckOwnerP2,
                il.Create(OpCodes.Ldnull),
                il.Create(OpCodes.Stloc, locMat),
                il.Create(OpCodes.Ldloc, locOwnerPid),
                il.Create(OpCodes.Ldc_I4_2),
                il.Create(OpCodes.Bne_Un, lblFallbackP1),

                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, typeField),
                il.Create(OpCodes.Ldstr, "Speed"),
                il.Create(OpCodes.Call, vrefs.StringOpEquality),
                il.Create(OpCodes.Brfalse, lblP2CheckDamage),
                il.Create(OpCodes.Ldstr, "Materials/Units/AuraSpeedMatP2"),
                il.Create(OpCodes.Stloc, locP2Path),
                il.Create(OpCodes.Br, lblLoadP2Mat),

                lblP2CheckDamage,
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, typeField),
                il.Create(OpCodes.Ldstr, "Damage"),
                il.Create(OpCodes.Call, vrefs.StringOpEquality),
                il.Create(OpCodes.Brfalse, lblP2Shield),
                il.Create(OpCodes.Ldstr, "Materials/Units/AuraDamageMatP2"),
                il.Create(OpCodes.Stloc, locP2Path),
                il.Create(OpCodes.Br, lblLoadP2Mat),

                lblP2Shield,
                il.Create(OpCodes.Ldstr, "Materials/Units/AuraShieldMatP2"),
                il.Create(OpCodes.Stloc, locP2Path),

                lblLoadP2Mat,
                il.Create(OpCodes.Ldloc, locP2Path),
                il.Create(OpCodes.Call, vrefs.ResourcesLoadString),
                il.Create(OpCodes.Isinst, vrefs.MaterialType),
                il.Create(OpCodes.Stloc, locMat),

                lblFallbackP1,
                il.Create(OpCodes.Ldloc, locMat),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brtrue, lblApplyMr),
                il.Create(OpCodes.Ldloc, locP1Path),
                il.Create(OpCodes.Call, vrefs.ResourcesLoadString),
                il.Create(OpCodes.Isinst, vrefs.MaterialType),
                il.Create(OpCodes.Stloc, locMat),

                lblApplyMr,
                il.Create(OpCodes.Ldloc, locQuadTr),
                il.Create(OpCodes.Ldtoken, vrefs.MeshRendererType),
                il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle),
                il.Create(OpCodes.Callvirt, vrefs.ComponentGetComponentByType),
                il.Create(OpCodes.Isinst, vrefs.MeshRendererType),
                il.Create(OpCodes.Stloc, locMr),

                il.Create(OpCodes.Ldloc, locMr),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brfalse, lblSkipAll),
                il.Create(OpCodes.Ldloc, locMat),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brfalse, lblSkipAll),
                il.Create(OpCodes.Ldloc, locMr),
                il.Create(OpCodes.Ldloc, locMat),
                il.Create(OpCodes.Callvirt, vrefs.RendererSetSharedMaterial),

                lblSkipAll,
            ]);

            AppendBeforeFinalReturn(body, il, seq);
        });

        // 2. UnitAura.Update(): zero Transform.Find — sync faction switch via init() + rotate cached quad 18 deg/s on Damage
        var updateMethod = FwwPatches.FindMethod(uaType, "Update", p => p.Count == 0);
        EditBody(updateMethod, (body, il) =>
        {
            var first = body.Instructions[0];
            var lblCheckRot = il.Create(OpCodes.Nop);
            var lblDone = il.Create(OpCodes.Nop);
            var seq = new Instruction[]
            {
                il.Create(OpCodes.Call, appIsPaused),
                il.Create(OpCodes.Brtrue, lblDone),

                // Mid-battle capture / faction change sync
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, unitMainField),
                il.Create(OpCodes.Ldnull),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpEquality),
                il.Create(OpCodes.Brtrue, lblCheckRot),
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, unitMainField),
                il.Create(OpCodes.Ldfld, umPlayerIdField),
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, lastPlayerIdField),
                il.Create(OpCodes.Beq, lblCheckRot),
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Callvirt, initMethod),

                // 18.0 deg/s Y rotation on cached eclipseAuraQuadTr when type == "Damage"
                lblCheckRot,
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, typeField),
                il.Create(OpCodes.Ldstr, "Damage"),
                il.Create(OpCodes.Call, vrefs.StringOpEquality),
                il.Create(OpCodes.Brfalse, lblDone),
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, auraQuadTrField),
                il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit),
                il.Create(OpCodes.Brfalse, lblDone),
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, auraQuadTrField),
                il.Create(OpCodes.Ldc_R4, 0.0f),
                il.Create(OpCodes.Ldc_R4, 18.0f),
                il.Create(OpCodes.Call, vrefs.TimeGetDeltaTime),
                il.Create(OpCodes.Mul),
                il.Create(OpCodes.Ldc_R4, 0.0f),
                il.Create(OpCodes.Callvirt, vrefs.TransformRotate3),
                lblDone,
            };
            foreach (var ins in seq)
                il.InsertBefore(first, ins);
        });
    }

    private static void PatchUnitSpecialShowSpecial(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var usType = FwwPatches.FindType(module, "UnitSpecial");
        var appType = FwwPatches.FindType(module, "App");
        var barsPanel3DField = FwwPatches.FindField(appType, "barsPanel3D");
        var showSpecial = FwwPatches.FindMethod(usType, "showSpecial", p => p.Count == 2);

        var lastSpecialTimeField = new FieldDefinition(
            "lastSpecialTime",
            FieldAttributes.Private | FieldAttributes.Static,
            module.TypeSystem.Single);
        usType.Fields.Add(lastSpecialTimeField);

        var body = new MethodBody(showSpecial) { InitLocals = true };
        var locNow = new VariableDefinition(module.TypeSystem.Single);
        var locPrefab = new VariableDefinition(vrefs.GameObjectType);
        var locGo = new VariableDefinition(vrefs.GameObjectType);
        var locGoTr = new VariableDefinition(vrefs.TransformType);
        var locPos = new VariableDefinition(vrefs.Vector3Type);
        body.Variables.Add(locNow);
        body.Variables.Add(locPrefab);
        body.Variables.Add(locGo);
        body.Variables.Add(locGoTr);
        body.Variables.Add(locPos);

        var il = body.GetILProcessor();
        var lblRet = il.Create(OpCodes.Ret);
        var lblTimeOk = il.Create(OpCodes.Nop);
        var lblFallbackScale = il.Create(OpCodes.Nop);
        var lblSetPos = il.Create(OpCodes.Nop);

        // if (tr == null || string.IsNullOrEmpty(name)) return;
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, lblRet));

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Call, vrefs.StringIsNullOrEmpty));
        il.Append(il.Create(OpCodes.Brtrue, lblRet));

        // Cooldown guard: now = Time.time; if (lastSpecialTime > 0f && now >= lastSpecialTime && now - lastSpecialTime < 0.18f) return;
        il.Append(il.Create(OpCodes.Call, vrefs.TimeGetTime));
        il.Append(il.Create(OpCodes.Stloc, locNow));

        il.Append(il.Create(OpCodes.Ldsfld, lastSpecialTimeField));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.0f));
        il.Append(il.Create(OpCodes.Ble_Un, lblTimeOk));

        il.Append(il.Create(OpCodes.Ldloc, locNow));
        il.Append(il.Create(OpCodes.Ldsfld, lastSpecialTimeField));
        il.Append(il.Create(OpCodes.Blt_Un, lblTimeOk));

        il.Append(il.Create(OpCodes.Ldloc, locNow));
        il.Append(il.Create(OpCodes.Ldsfld, lastSpecialTimeField));
        il.Append(il.Create(OpCodes.Sub));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.18f));
        il.Append(il.Create(OpCodes.Blt, lblRet));

        il.Append(lblTimeOk);
        il.Append(il.Create(OpCodes.Ldloc, locNow));
        il.Append(il.Create(OpCodes.Stsfld, lastSpecialTimeField));

        // GameObject prefab = Resources.Load("Prefabs/Units/Special/" + name) as GameObject;
        il.Append(il.Create(OpCodes.Ldstr, "Prefabs/Units/Special/"));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Call, vrefs.StringConcat2));
        il.Append(il.Create(OpCodes.Call, vrefs.ResourcesLoadString));
        il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
        il.Append(il.Create(OpCodes.Stloc, locPrefab));
        il.Append(il.Create(OpCodes.Ldloc, locPrefab));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, lblRet));

        // GameObject go = Object.Instantiate(prefab) as GameObject;
        il.Append(il.Create(OpCodes.Ldloc, locPrefab));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectInstantiate1));
        il.Append(il.Create(OpCodes.Isinst, vrefs.GameObjectType));
        il.Append(il.Create(OpCodes.Stloc, locGo));
        il.Append(il.Create(OpCodes.Ldloc, locGo));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, lblRet));

        il.Append(il.Create(OpCodes.Ldloc, locGo));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.GameObjectGetTransform));
        il.Append(il.Create(OpCodes.Stloc, locGoTr));

        // Parent to App.barsPanel3D so NGUI Label (scale 40) batches cleanly in world-space UIPanel!
        il.Append(il.Create(OpCodes.Ldsfld, barsPanel3DField));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, lblFallbackScale));

        il.Append(il.Create(OpCodes.Ldloc, locGoTr));
        il.Append(il.Create(OpCodes.Ldsfld, barsPanel3DField));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetParent));

        il.Append(il.Create(OpCodes.Ldloc, locGoTr));
        foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 1.0f, 1.0f, 1.0f))
            il.Append(ins);
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));
        il.Append(il.Create(OpCodes.Br, lblSetPos));

        il.Append(lblFallbackScale);
        il.Append(il.Create(OpCodes.Ldloc, locGoTr));
        foreach (var ins in EmitNewVec3(il, vrefs.Vector3Ctor3, 0.05f, 0.05f, 0.05f))
            il.Append(ins);
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));

        // go.transform.position = tr.position + new Vector3(0f, 2.2f, 0f);
        il.Append(lblSetPos);
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformGetPosition));
        il.Append(il.Create(OpCodes.Stloc, locPos));

        il.Append(il.Create(OpCodes.Ldloc, locGoTr));
        il.Append(il.Create(OpCodes.Ldloca_S, locPos));
        il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3XField));
        il.Append(il.Create(OpCodes.Ldloca_S, locPos));
        il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3YField));
        il.Append(il.Create(OpCodes.Ldc_R4, 2.2f));
        il.Append(il.Create(OpCodes.Add));
        il.Append(il.Create(OpCodes.Ldloca_S, locPos));
        il.Append(il.Create(OpCodes.Ldfld, vrefs.Vector3ZField));
        il.Append(il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetPosition));

        // Object.Destroy(go, 1.8f);
        il.Append(il.Create(OpCodes.Ldloc, locGo));
        il.Append(il.Create(OpCodes.Ldc_R4, 1.8f));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectDestroyTimed));

        il.Append(lblRet);
        body.OptimizeMacros();
        showSpecial.Body = body;
    }

    // =========================================================================
    // 14. Faz 5: MenuPoints Campaign Nodes (LOCK-01 Player 0 Disabled Ash & 0.65Hz Pulse)
    // =========================================================================

    private static void PatchMenuPointsCampaignNodes(ModuleDefinition module)
    {
        var mpType = FwwPatches.FindType(module, "MenuPoints");

        // A. MenuPoints.setPointDisabled(Transform): setPointBackIcon(point, 2) -> setPointBackIcon(point, 0)
        //    Eliminates enemy fire1player2 behind locked campaign nodes so locked nodes stay 0% emissive ("empty").
        var setDisabled = FwwPatches.FindMethod(
            mpType,
            "setPointDisabled",
            p => p.Count == 1 && p[0].ParameterType.Name == "Transform");

        EditBody(setDisabled, (body, il) =>
        {
            var backCall = body.Instructions.FirstOrDefault(
                ins => (ins.OpCode == OpCodes.Call || ins.OpCode == OpCodes.Callvirt)
                    && ins.Operand is MethodReference mr
                    && mr.Name == "setPointBackIcon"
                    && mr.DeclaringType.Name == "MenuPoints")
                ?? throw new InvalidOperationException("MenuPoints.setPointDisabled: setPointBackIcon call not found");

            var argIns = backCall.Previous
                ?? throw new InvalidOperationException("MenuPoints.setPointDisabled: missing playerId constant before setPointBackIcon");

            bool isConst2 = argIns.OpCode == OpCodes.Ldc_I4_2
                || (argIns.OpCode == OpCodes.Ldc_I4 && argIns.Operand is int iv && iv == 2)
                || (argIns.OpCode == OpCodes.Ldc_I4_S && argIns.Operand is sbyte sv && sv == 2);
            if (!isConst2)
            {
                throw new InvalidOperationException(
                    $"MenuPoints.setPointDisabled: expected ldc.i4.2 before setPointBackIcon, got {argIns.OpCode} ({argIns.Operand})");
            }

            il.Replace(argIns, il.Create(OpCodes.Ldc_I4, 0));
        });

        // B. MenuPoints.showPointNew(Transform): TweenScale.Begin(go, 0.8f -> 1.54f, scale * (1.1f -> 1.035f))
        //    Replaces cartoon 0.8s / 1.1x bounce with restrained 0.65 Hz (1.54s) / 1.035x crimson magma pulse.
        var showNew = FwwPatches.FindMethod(
            mpType,
            "showPointNew",
            p => p.Count == 1 && p[0].ParameterType.Name == "Transform");

        EditBody(showNew, (body, il) =>
        {
            bool hasTweenBegin = body.Instructions.Any(
                ins => ins.OpCode == OpCodes.Call
                    && ins.Operand is MethodReference mr
                    && mr.Name == "Begin"
                    && mr.DeclaringType.Name == "TweenScale");
            if (!hasTweenBegin)
                throw new InvalidOperationException("MenuPoints.showPointNew: TweenScale.Begin call not found");

            int durCount = 0;
            int scaleCount = 0;
            for (int i = 0; i < body.Instructions.Count; i++)
            {
                var ins = body.Instructions[i];
                if (ins.OpCode == OpCodes.Ldc_R4 && ins.Operand is float fv)
                {
                    if (Math.Abs(fv - 0.8f) < 1e-4f)
                    {
                        il.Replace(ins, il.Create(OpCodes.Ldc_R4, 1.54f));
                        durCount++;
                    }
                    else if (Math.Abs(fv - 1.1f) < 1e-4f)
                    {
                        il.Replace(ins, il.Create(OpCodes.Ldc_R4, 1.035f));
                        scaleCount++;
                    }
                }
            }

            if (durCount != 1 || scaleCount != 1)
            {
                throw new InvalidOperationException(
                    $"MenuPoints.showPointNew: expected single 0.8f and 1.1f float constants, matched dur={durCount}, scale={scaleCount}");
            }
        });
    }

    private sealed class EclipseUnity4Refs
    {
        public TypeReference ColorType { get; }
        public MethodReference ColorCtor4 { get; }
        public TypeReference Vector3Type { get; }
        public MethodReference Vector3Ctor3 { get; }
        public FieldReference Vector3XField { get; }
        public FieldReference Vector3YField { get; }
        public FieldReference Vector3ZField { get; }
        public TypeReference GameObjectType { get; }
        public MethodReference GameObjectGetTransform { get; }
        public MethodReference GameObjectSetActive { get; }
        public MethodReference GameObjectGetComponentByType { get; }
        public MethodReference GameObjectGetComponentsInChildren2 { get; }
        public TypeReference ComponentType { get; }
        public TypeReference TransformType { get; }
        public MethodReference TransformGetPosition { get; }
        public MethodReference TransformSetPosition { get; }
        public MethodReference TransformSetLocalPosition { get; }
        public MethodReference TransformSetLocalEulerAngles { get; }
        public MethodReference TransformGetParent { get; }
        public MethodReference TransformSetParent { get; }
        public MethodReference TransformGetChildCount { get; }
        public MethodReference TransformGetChild { get; }
        public MethodReference TransformSetLocalScale { get; }
        public MethodReference TransformFind { get; }
        public MethodReference TransformLookAtVec3 { get; }
        public MethodReference TransformRotate3 { get; }
        public TypeReference MeshRendererType { get; }
        public MethodReference RendererGetSharedMaterial { get; }
        public MethodReference RendererSetSharedMaterial { get; }
        public TypeReference MaterialType { get; }
        public MethodReference ParticleSystemPlay { get; }
        public MethodReference ParticleSystemSetStartColor { get; }
        public TypeReference AnimationType { get; }
        public MethodReference AnimationPlay0 { get; }
        public MethodReference AnimationStop0 { get; }
        public MethodReference TimeGetTime { get; }
        public MethodReference TimeGetDeltaTime { get; }
        public MethodReference MathfClampInt { get; }
        public MethodReference MathfClamp01 { get; }
        public MethodReference MathfMinFloat { get; }
        public MethodReference MathfMaxFloat { get; }
        public MethodReference UnityObjectInstantiate1 { get; }
        public MethodReference UnityObjectDestroy1 { get; }
        public MethodReference UnityObjectDestroyTimed { get; }
        public MethodReference UnityObjectGetName { get; }
        public MethodReference UnityObjectSetName { get; }
        public MethodReference UnityObjectOpImplicit { get; }
        public MethodReference UnityObjectOpEquality { get; }
        public MethodReference ComponentGetTransform { get; }
        public MethodReference ComponentGetGameObject { get; }
        public MethodReference ComponentGetComponentByType { get; }
        public MethodReference ResourcesLoadString { get; }
        public MethodReference TypeGetTypeFromHandle { get; }
        public MethodReference Int32ToString { get; }
        public MethodReference StringOpEquality { get; }
        public MethodReference StringOpInequality { get; }
        public MethodReference StringConcat2 { get; }
        public MethodReference StringStartsWith1 { get; }
        public MethodReference StringContains1 { get; }
        public MethodReference StringToLowerInvariant { get; }
        public MethodReference StringIsNullOrEmpty { get; }
        public TypeReference UIWidgetType { get; }
        public MethodReference UIWidgetSetColor { get; }
        public MethodReference UILabelGetText { get; }
        public MethodReference UILabelSetText { get; }
        public TypeReference TweenScaleType { get; }
        public MethodReference TweenColorBegin { get; }
        public MethodReference TweenScaleBegin { get; }
        public FieldReference UITweenerDelayField { get; }

        public EclipseUnity4Refs(ModuleDefinition targetModule)
        {
            var resolver = targetModule.AssemblyResolver;

            var unityRef = targetModule.AssemblyReferences.FirstOrDefault(r => r.Name == "UnityEngine")
                ?? throw new InvalidOperationException("UnityEngine reference missing");
            var unityMod = resolver.Resolve(unityRef).MainModule;

            var mscorlibRef = targetModule.AssemblyReferences.FirstOrDefault(r => r.Name == "mscorlib")
                ?? throw new InvalidOperationException("mscorlib reference missing");
            var mscorlibMod = resolver.Resolve(mscorlibRef).MainModule;

            var fpRef = targetModule.AssemblyReferences.FirstOrDefault(r => r.Name == "Assembly-CSharp-firstpass")
                ?? throw new InvalidOperationException("Assembly-CSharp-firstpass reference missing");
            var fpMod = resolver.Resolve(fpRef).MainModule;

            var colorDef = unityMod.GetType("UnityEngine.Color")!;
            ColorType = targetModule.ImportReference(colorDef);
            ColorCtor4 = targetModule.ImportReference(colorDef.Methods.Single(m => m.Name == ".ctor" && m.Parameters.Count == 4));

            var vec3Def = unityMod.GetType("UnityEngine.Vector3")!;
            Vector3Type = targetModule.ImportReference(vec3Def);
            Vector3Ctor3 = targetModule.ImportReference(vec3Def.Methods.Single(m => m.Name == ".ctor" && m.Parameters.Count == 3));
            Vector3XField = targetModule.ImportReference(vec3Def.Fields.Single(f => f.Name == "x"));
            Vector3YField = targetModule.ImportReference(vec3Def.Fields.Single(f => f.Name == "y"));
            Vector3ZField = targetModule.ImportReference(vec3Def.Fields.Single(f => f.Name == "z"));

            var goDef = unityMod.GetType("UnityEngine.GameObject")!;
            GameObjectType = targetModule.ImportReference(goDef);
            GameObjectGetTransform = targetModule.ImportReference(goDef.Methods.Single(m => m.Name == "get_transform" && m.Parameters.Count == 0));
            GameObjectSetActive = targetModule.ImportReference(goDef.Methods.Single(m => m.Name == "SetActive" && m.Parameters.Count == 1));
            GameObjectGetComponentByType = targetModule.ImportReference(
                goDef.Methods.Single(m => m.Name == "GetComponent" && !m.HasGenericParameters && m.Parameters.Count == 1 && m.Parameters[0].ParameterType.Name == "Type"));
            GameObjectGetComponentsInChildren2 = targetModule.ImportReference(
                goDef.Methods.Single(m => m.Name == "GetComponentsInChildren" && !m.HasGenericParameters && m.Parameters.Count == 2));

            var compDef = unityMod.GetType("UnityEngine.Component")!;
            ComponentType = targetModule.ImportReference(compDef);
            ComponentGetTransform = targetModule.ImportReference(compDef.Methods.Single(m => m.Name == "get_transform" && m.Parameters.Count == 0));
            ComponentGetGameObject = targetModule.ImportReference(compDef.Methods.Single(m => m.Name == "get_gameObject" && m.Parameters.Count == 0));
            ComponentGetComponentByType = targetModule.ImportReference(
                compDef.Methods.Single(m => m.Name == "GetComponent" && !m.HasGenericParameters && m.Parameters.Count == 1 && m.Parameters[0].ParameterType.Name == "Type"));

            var trDef = unityMod.GetType("UnityEngine.Transform")!;
            TransformType = targetModule.ImportReference(trDef);
            TransformGetParent = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "get_parent" && m.Parameters.Count == 0));
            TransformSetParent = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "set_parent" && m.Parameters.Count == 1));
            TransformGetChildCount = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "get_childCount" && m.Parameters.Count == 0));
            TransformGetChild = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "GetChild" && m.Parameters.Count == 1));
            TransformSetLocalScale = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "set_localScale" && m.Parameters.Count == 1));
            TransformGetPosition = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "get_position" && m.Parameters.Count == 0));
            TransformSetPosition = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "set_position" && m.Parameters.Count == 1));
            TransformSetLocalPosition = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "set_localPosition" && m.Parameters.Count == 1));
            TransformSetLocalEulerAngles = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "set_localEulerAngles" && m.Parameters.Count == 1));
            TransformFind = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "Find" && m.Parameters.Count == 1));
            TransformLookAtVec3 = targetModule.ImportReference(
                trDef.Methods.Single(m => m.Name == "LookAt" && m.Parameters.Count == 1 && m.Parameters[0].ParameterType.Name == "Vector3"));
            TransformRotate3 = targetModule.ImportReference(
                trDef.Methods.Single(m => m.Name == "Rotate" && m.Parameters.Count == 3
                    && m.Parameters[0].ParameterType.Name == "Single"
                    && m.Parameters[1].ParameterType.Name == "Single"
                    && m.Parameters[2].ParameterType.Name == "Single"));

            var rendererDef = unityMod.GetType("UnityEngine.Renderer")!;
            RendererGetSharedMaterial = targetModule.ImportReference(rendererDef.Methods.Single(m => m.Name == "get_sharedMaterial" && m.Parameters.Count == 0));
            RendererSetSharedMaterial = targetModule.ImportReference(rendererDef.Methods.Single(m => m.Name == "set_sharedMaterial" && m.Parameters.Count == 1));

            var mrDef = unityMod.GetType("UnityEngine.MeshRenderer")!;
            MeshRendererType = targetModule.ImportReference(mrDef);

            var matDef = unityMod.GetType("UnityEngine.Material")!;
            MaterialType = targetModule.ImportReference(matDef);

            var psDef = unityMod.GetType("UnityEngine.ParticleSystem")!;
            ParticleSystemPlay = targetModule.ImportReference(psDef.Methods.Single(m => m.Name == "Play" && m.Parameters.Count == 0));
            ParticleSystemSetStartColor = targetModule.ImportReference(psDef.Methods.Single(m => m.Name == "set_startColor" && m.Parameters.Count == 1));

            var animDef = unityMod.GetType("UnityEngine.Animation")!;
            AnimationType = targetModule.ImportReference(animDef);
            AnimationPlay0 = targetModule.ImportReference(animDef.Methods.Single(m => m.Name == "Play" && m.Parameters.Count == 0));
            AnimationStop0 = targetModule.ImportReference(animDef.Methods.Single(m => m.Name == "Stop" && m.Parameters.Count == 0));

            var timeDef = unityMod.GetType("UnityEngine.Time")!;
            TimeGetTime = targetModule.ImportReference(timeDef.Methods.Single(m => m.Name == "get_time" && m.Parameters.Count == 0));
            TimeGetDeltaTime = targetModule.ImportReference(timeDef.Methods.Single(m => m.Name == "get_deltaTime" && m.Parameters.Count == 0));

            var mathfDef = unityMod.GetType("UnityEngine.Mathf")!;
            MathfClampInt = targetModule.ImportReference(
                mathfDef.Methods.Single(m => m.Name == "Clamp" && m.Parameters.Count == 3 && m.Parameters[0].ParameterType.Name == "Int32"));
            MathfClamp01 = targetModule.ImportReference(
                mathfDef.Methods.Single(m => m.Name == "Clamp01" && m.Parameters.Count == 1));
            MathfMinFloat = targetModule.ImportReference(
                mathfDef.Methods.Single(m => m.Name == "Min" && m.Parameters.Count == 2 && m.Parameters[0].ParameterType.Name == "Single"));
            MathfMaxFloat = targetModule.ImportReference(
                mathfDef.Methods.Single(m => m.Name == "Max" && m.Parameters.Count == 2 && m.Parameters[0].ParameterType.Name == "Single"));

            var uobjDef = unityMod.GetType("UnityEngine.Object")!;
            UnityObjectOpImplicit = targetModule.ImportReference(uobjDef.Methods.Single(m => m.Name == "op_Implicit" && m.Parameters.Count == 1));
            UnityObjectOpEquality = targetModule.ImportReference(uobjDef.Methods.Single(m => m.Name == "op_Equality" && m.Parameters.Count == 2));
            UnityObjectInstantiate1 = targetModule.ImportReference(uobjDef.Methods.Single(m => m.Name == "Instantiate" && !m.HasGenericParameters && m.Parameters.Count == 1));
            UnityObjectDestroy1 = targetModule.ImportReference(uobjDef.Methods.Single(m => m.Name == "Destroy" && m.Parameters.Count == 1));
            UnityObjectDestroyTimed = targetModule.ImportReference(uobjDef.Methods.Single(m => m.Name == "Destroy" && m.Parameters.Count == 2));
            UnityObjectGetName = targetModule.ImportReference(uobjDef.Methods.Single(m => m.Name == "get_name" && m.Parameters.Count == 0));
            UnityObjectSetName = targetModule.ImportReference(uobjDef.Methods.Single(m => m.Name == "set_name" && m.Parameters.Count == 1));

            var resDef = unityMod.GetType("UnityEngine.Resources")!;
            ResourcesLoadString = targetModule.ImportReference(
                resDef.Methods.Single(m => m.Name == "Load" && !m.HasGenericParameters && m.Parameters.Count == 1 && m.Parameters[0].ParameterType.Name == "String"));

            var sysTypeDef = mscorlibMod.GetType("System.Type")!;
            TypeGetTypeFromHandle = targetModule.ImportReference(sysTypeDef.Methods.Single(m => m.Name == "GetTypeFromHandle" && m.Parameters.Count == 1));

            var intDef = mscorlibMod.GetType("System.Int32")!;
            Int32ToString = targetModule.ImportReference(intDef.Methods.Single(m => m.Name == "ToString" && m.Parameters.Count == 0));

            var strDef = mscorlibMod.GetType("System.String")!;
            StringOpEquality = targetModule.ImportReference(strDef.Methods.Single(m => m.Name == "op_Equality" && m.Parameters.Count == 2));
            StringOpInequality = targetModule.ImportReference(strDef.Methods.Single(m => m.Name == "op_Inequality" && m.Parameters.Count == 2));
            StringConcat2 = targetModule.ImportReference(
                strDef.Methods.Single(m => m.Name == "Concat" && m.Parameters.Count == 2 && m.Parameters[0].ParameterType.Name == "String" && m.Parameters[1].ParameterType.Name == "String"));
            StringStartsWith1 = targetModule.ImportReference(
                strDef.Methods.Single(m => m.Name == "StartsWith" && m.Parameters.Count == 1 && m.Parameters[0].ParameterType.Name == "String"));
            StringContains1 = targetModule.ImportReference(
                strDef.Methods.Single(m => m.Name == "Contains" && m.Parameters.Count == 1 && m.Parameters[0].ParameterType.Name == "String"));
            StringToLowerInvariant = targetModule.ImportReference(
                strDef.Methods.Single(m => m.Name == "ToLowerInvariant" && m.Parameters.Count == 0));
            StringIsNullOrEmpty = targetModule.ImportReference(
                strDef.Methods.Single(m => m.Name == "IsNullOrEmpty" && m.Parameters.Count == 1));

            var uiWidgetDef = fpMod.GetType("UIWidget")!;
            UIWidgetType = targetModule.ImportReference(uiWidgetDef);
            UIWidgetSetColor = targetModule.ImportReference(uiWidgetDef.Methods.Single(m => m.Name == "set_color" && m.Parameters.Count == 1));

            var uiLabelDef = fpMod.GetType("UILabel")!;
            UILabelGetText = targetModule.ImportReference(uiLabelDef.Methods.Single(m => m.Name == "get_text" && m.Parameters.Count == 0));
            UILabelSetText = targetModule.ImportReference(uiLabelDef.Methods.Single(m => m.Name == "set_text" && m.Parameters.Count == 1));

            var tweenColorDef = fpMod.GetType("TweenColor")!;
            TweenColorBegin = targetModule.ImportReference(tweenColorDef.Methods.Single(m => m.Name == "Begin" && m.Parameters.Count == 3));

            var tweenScaleDef = fpMod.GetType("TweenScale")!;
            TweenScaleType = targetModule.ImportReference(tweenScaleDef);
            TweenScaleBegin = targetModule.ImportReference(tweenScaleDef.Methods.Single(m => m.Name == "Begin" && m.Parameters.Count == 3));

            var uiTweenerDef = fpMod.GetType("UITweener")!;
            UITweenerDelayField = targetModule.ImportReference(uiTweenerDef.Fields.Single(f => f.Name == "delay"));
        }
    }
}
