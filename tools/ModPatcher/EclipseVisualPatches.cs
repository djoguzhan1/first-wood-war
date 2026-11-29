using Mono.Cecil;
using Mono.Cecil.Cil;
using Mono.Cecil.Rocks;

namespace ModPatcher;

/// <summary>
/// LOCK-03 Whitelisted Pure-Visual &amp; KİLİT-5 Kinetic IL Patches ("Tutulma &amp; İçten Yanma" — Katman A v2.4).
/// Zero touch to gameplay, economy, map logic, or any of the 31 VANILLA_GUARD_US methods.
/// Strictly imports all types/methods from Unity 4 Mono 2.0 (mscorlib 2.0.5.0 / UnityEngine / firstpass).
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

        // 3. LinkerVillageCatchColors.buildRamp + createForPlayer & LinkerVillageCatch.OnEnable / setColor
        var createForPlayer = AddLinkerVillageCatchColorsFactories(module, vrefs);
        patched.Add("LinkerVillageCatchColors.buildRamp");
        patched.Add("LinkerVillageCatchColors.createForPlayer");
        PatchLinkerVillageCatch(module, vrefs, createForPlayer);
        patched.Add("LinkerVillageCatch.ensureEclipsePalette");
        patched.Add("LinkerVillageCatch.OnEnable");
        patched.Add("LinkerVillageCatch.setColor");

        // 4. LOCK-01 & LOCK-04 Static Tier Material Routing (T0 0% -> T3 <=48%, UnitsPull Zero-Leak, 3D Podium Sync)
        var getUnitMatPath = AddPlayersGetEclipseUnitMaterialPath(module, vrefs);
        patched.Add("Players.getEclipseUnitMaterialPath");
        var changeUnitBump = AddMaterialChangerChangeUnitBump(module, vrefs);
        patched.Add("MaterialChanger.changeUnit(int,bool)");
        var changeUnitByPath = AddMaterialChangerChangeUnitByPath(module, vrefs);
        patched.Add("MaterialChanger.changeUnitByPath");
        PatchUnitMainSetupMaterialBump(module, vrefs, getUnitMatPath, changeUnitByPath);
        patched.Add("UnitMain.setupMaterial(int,bool)");
        PatchUpgradesPlatformUnitCreateUnit(module);
        patched.Add("UpgradesPlatformUnit.createUnit");

        // 5. ItemWindow.updateLight() + GateButton.lockBuild()
        PatchItemWindowUpdateLight(module, vrefs);
        patched.Add("ItemWindow.updateLight");
        PatchGateButtonLockBuild(module, vrefs);
        patched.Add("GateButton.lockBuild");

        // 6. KİLİT-5 Faz 2 UI Kinetic Locks:
        //    - LinkerCastleIcon.setText(int): cancel forbidden 2.0x bounce, replace with 120ms edge corona pulse
        PatchLinkerCastleIconSetText(module, vrefs, getEclipseColor);
        patched.Add("LinkerCastleIcon.setText");

        //    - Window modal backdrop (#0D0E11C8 in 240ms) & 240ms carbon-settle open/close transitions
        PatchWindowModalAndTiming(module, vrefs);
        patched.Add("Window.lockProcedure");
        patched.Add("Window.show(float,bool)");
        patched.Add("Window.hide");
        patched.Add("Window/$_doContentTween$1422/$.MoveNext");

        //    - ItemWindow & UnitButton 180ms EASE-CARBON-SETTLE + 35ms staggered slot reveal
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
        var onTelegraph = AddNeutralBotAnimationKillTelegraph(module, vrefs, spawnRune);
        patched.Add("NeutralBotAnimationKill.OnAnimationTelegraph");
        PatchNeutralBotAmbushHooks(module, vrefs, spawnRune, onTelegraph);
        patched.Add("NeutralBotAnimationKill.OnCondition");
        patched.Add("NeutralBotTrigger.OnTrigger");
        patched.Add("NeutralBotRadius.OnCondition");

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

    private static Instruction[] EmitNewColor(ILProcessor il, MethodReference colorCtor4, float r, float g, float b, float a) =>
    [
        il.Create(OpCodes.Ldc_R4, r),
        il.Create(OpCodes.Ldc_R4, g),
        il.Create(OpCodes.Ldc_R4, b),
        il.Create(OpCodes.Ldc_R4, a),
        il.Create(OpCodes.Newobj, colorCtor4),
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
        var lblP5 = il.Create(OpCodes.Nop);
        var lblDefault = il.Create(OpCodes.Nop);

        // if (playerId == 1) return #FFD470 (1.0f, 0.8313726f, 0.4392157f, 1.0f)
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Bne_Un, lblP2));
        foreach (var ins in EmitNewColor(il, vrefs.ColorCtor4, 1.0f, 0.8313726f, 0.4392157f, 1.0f))
            il.Append(ins);
        il.Append(il.Create(OpCodes.Ret));

        // if (playerId == 2) return #FF1A24 (1.0f, 0.1019608f, 0.1411765f, 1.0f)
        il.Append(lblP2);
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_2));
        il.Append(il.Create(OpCodes.Bne_Un, lblP5));
        foreach (var ins in EmitNewColor(il, vrefs.ColorCtor4, 1.0f, 0.1019608f, 0.1411765f, 1.0f))
            il.Append(ins);
        il.Append(il.Create(OpCodes.Ret));

        // if (playerId == 5) return #C8D0DC (0.7843137f, 0.8156863f, 0.8627451f, 1.0f)
        il.Append(lblP5);
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_5));
        il.Append(il.Create(OpCodes.Bne_Un, lblDefault));
        foreach (var ins in EmitNewColor(il, vrefs.ColorCtor4, 0.7843137f, 0.8156863f, 0.8627451f, 1.0f))
            il.Append(ins);
        il.Append(il.Create(OpCodes.Ret));

        // default / Player 0: Cold Ash #202328 (0.1254902f, 0.1372549f, 0.1568628f, 1.0f)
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

    private static MethodDefinition AddLinkerVillageCatchColorsFactories(ModuleDefinition module, EclipseUnity4Refs vrefs)
    {
        var lvccType = FwwPatches.FindType(module, "LinkerVillageCatchColors");
        var lvccCtor = FwwPatches.FindMethod(lvccType, ".ctor", p => p.Count == 0);
        var colorArrType = new ArrayType(vrefs.ColorType);

        var buildRamp = new MethodDefinition(
            "buildRamp",
            MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig,
            colorArrType);
        foreach (var pname in new[] { "r1", "g1", "b1", "r2", "g2", "b2", "r3", "g3", "b3" })
            buildRamp.Parameters.Add(new ParameterDefinition(pname, ParameterAttributes.None, module.TypeSystem.Single));

        {
            var body = new MethodBody(buildRamp) { InitLocals = true };
            var locArr = new VariableDefinition(colorArrType);
            body.Variables.Add(locArr);
            var il = body.GetILProcessor();

            il.Append(il.Create(OpCodes.Ldc_I4_5));
            il.Append(il.Create(OpCodes.Newarr, vrefs.ColorType));
            il.Append(il.Create(OpCodes.Stloc, locArr));

            void EmitSetSlot(int idx, Action emitColor)
            {
                il.Append(il.Create(OpCodes.Ldloc, locArr));
                il.Append(il.Create(OpCodes.Ldc_I4, idx));
                il.Append(il.Create(OpCodes.Ldelema, vrefs.ColorType));
                emitColor();
                il.Append(il.Create(OpCodes.Stobj, vrefs.ColorType));
            }

            EmitSetSlot(0, () =>
            {
                il.Append(il.Create(OpCodes.Ldarg_0));
                il.Append(il.Create(OpCodes.Ldarg_1));
                il.Append(il.Create(OpCodes.Ldarg_2));
                il.Append(il.Create(OpCodes.Ldc_R4, 0.0f));
                il.Append(il.Create(OpCodes.Newobj, vrefs.ColorCtor4));
            });
            EmitSetSlot(1, () =>
            {
                il.Append(il.Create(OpCodes.Ldarg_0));
                il.Append(il.Create(OpCodes.Ldarg_1));
                il.Append(il.Create(OpCodes.Ldarg_2));
                il.Append(il.Create(OpCodes.Ldc_R4, 0.82f));
                il.Append(il.Create(OpCodes.Newobj, vrefs.ColorCtor4));
            });
            EmitSetSlot(2, () =>
            {
                il.Append(il.Create(OpCodes.Ldarg_3));
                il.Append(il.Create(OpCodes.Ldarg_S, buildRamp.Parameters[4]));
                il.Append(il.Create(OpCodes.Ldarg_S, buildRamp.Parameters[5]));
                il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
                il.Append(il.Create(OpCodes.Newobj, vrefs.ColorCtor4));
            });
            EmitSetSlot(3, () =>
            {
                il.Append(il.Create(OpCodes.Ldarg_S, buildRamp.Parameters[6]));
                il.Append(il.Create(OpCodes.Ldarg_S, buildRamp.Parameters[7]));
                il.Append(il.Create(OpCodes.Ldarg_S, buildRamp.Parameters[8]));
                il.Append(il.Create(OpCodes.Ldc_R4, 0.54f));
                il.Append(il.Create(OpCodes.Newobj, vrefs.ColorCtor4));
            });
            EmitSetSlot(4, () =>
            {
                foreach (var ins in EmitNewColor(il, vrefs.ColorCtor4, 0.1254902f, 0.1372549f, 0.1568628f, 0.0f))
                    il.Append(ins);
            });

            il.Append(il.Create(OpCodes.Ldloc, locArr));
            il.Append(il.Create(OpCodes.Ret));
            body.OptimizeMacros();
            buildRamp.Body = body;
            lvccType.Methods.Add(buildRamp);
        }

        var createForPlayer = new MethodDefinition(
            "createForPlayer",
            MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig,
            lvccType);
        createForPlayer.Parameters.Add(new ParameterDefinition("playerId", ParameterAttributes.None, module.TypeSystem.Int32));

        {
            var body = new MethodBody(createForPlayer) { InitLocals = true };
            var locObj = new VariableDefinition(lvccType);
            var locRamp = new VariableDefinition(colorArrType);
            body.Variables.Add(locObj);
            body.Variables.Add(locRamp);
            var il = body.GetILProcessor();

            il.Append(il.Create(OpCodes.Newobj, lvccCtor));
            il.Append(il.Create(OpCodes.Stloc, locObj));

            var lblP2 = il.Create(OpCodes.Nop);
            var lblP5 = il.Create(OpCodes.Nop);
            var lblAssign = il.Create(OpCodes.Nop);

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldc_I4_2));
            il.Append(il.Create(OpCodes.Beq, lblP2));
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldc_I4_5));
            il.Append(il.Create(OpCodes.Beq, lblP5));

            foreach (float v in new[] { 1.0f, 0.9882353f, 0.9098039f, 1.0f, 0.8313726f, 0.4392157f, 0.8509804f, 0.5725490f, 0.1490196f })
                il.Append(il.Create(OpCodes.Ldc_R4, v));
            il.Append(il.Create(OpCodes.Call, buildRamp));
            il.Append(il.Create(OpCodes.Stloc, locRamp));
            il.Append(il.Create(OpCodes.Br, lblAssign));

            il.Append(lblP2);
            foreach (float v in new[] { 1.0f, 0.3019608f, 0.2196078f, 1.0f, 0.1019608f, 0.1411765f, 0.6196078f, 0.0431373f, 0.0784314f })
                il.Append(il.Create(OpCodes.Ldc_R4, v));
            il.Append(il.Create(OpCodes.Call, buildRamp));
            il.Append(il.Create(OpCodes.Stloc, locRamp));
            il.Append(il.Create(OpCodes.Br, lblAssign));

            il.Append(lblP5);
            foreach (float v in new[] { 0.9098039f, 0.9333333f, 0.9607843f, 0.7843137f, 0.8156863f, 0.8627451f, 0.4352941f, 0.4627451f, 0.5098039f })
                il.Append(il.Create(OpCodes.Ldc_R4, v));
            il.Append(il.Create(OpCodes.Call, buildRamp));
            il.Append(il.Create(OpCodes.Stloc, locRamp));

            il.Append(lblAssign);
            for (int c = 1; c <= 6; c++)
            {
                var cf = FwwPatches.FindField(lvccType, $"colors{c}");
                il.Append(il.Create(OpCodes.Ldloc, locObj));
                il.Append(il.Create(OpCodes.Ldloc, locRamp));
                il.Append(il.Create(OpCodes.Stfld, cf));
            }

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
            (int slotIdx, int pid)[] mappings = [(0, 1), (1, 2), (2, 1), (3, 2), (4, 5)];
            foreach (var (slotIdx, pid) in mappings)
            {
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

        {
            var body = new MethodBody(onEnableMethod) { InitLocals = false };
            var il = body.GetILProcessor();
            var lblRet = il.Create(OpCodes.Ret);

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Call, ensureMethod));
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
        });
    }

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

        // if (playerId == 5) return "Materials/Units/Player5";
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_5));
        il.Append(il.Create(OpCodes.Bne_Un, lblNotP5));
        il.Append(il.Create(OpCodes.Ldstr, "Materials/Units/Player5"));
        il.Append(il.Create(OpCodes.Ret));

        // if (playerId != 1 && playerId != 2) return "Materials/Units/QuenchAsh";
        il.Append(lblNotP5);
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Beq, lblP1OrP2));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_2));
        il.Append(il.Create(OpCodes.Beq, lblP1OrP2));
        il.Append(il.Create(OpCodes.Ldstr, "Materials/Units/QuenchAsh"));
        il.Append(il.Create(OpCodes.Ret));

        // string prefix = (playerId == 2) ? "Materials/Units/Player2" : "Materials/Units/Player1";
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

        // if (isWorker || branch == 20 || (branch < 18 && level <= 0)) return prefix; (T0 = 0.0% crack & 20-0 Worker!)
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

        // if (branch >= 18 || level == 3) return prefix + "_R0"; (18-0..3 Summons, 19-2/5 Skeletons & T2 Lv3 16-24%)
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

        // if (level == 1 || level == 4) return prefix + "_R1"; (T1 Lv1 3-6% & T2+ Lv4 26-34%)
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

        // level == 2 || level >= 5 -> return prefix + "_R2"; (T1+ Lv2 8-12% & T3 Lv5 38-48%)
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

        // int br = 0, lv = 0; if (this.unit != null) { br = this.unit.branch; lv = this.unit.level; }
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

    private static void PatchUpgradesPlatformUnitCreateUnit(ModuleDefinition module)
    {
        var upuType = FwwPatches.FindType(module, "UpgradesPlatformUnit");
        var umType = FwwPatches.FindType(module, "UnitMain");
        var udbiType = FwwPatches.FindType(module, "UnitDataBranchItem");
        var createUnit = FwwPatches.FindMethod(upuType, "createUnit", p => p.Count == 0);
        var typeField = FwwPatches.FindField(upuType, "type");
        var itemField = FwwPatches.FindField(upuType, "item");
        var unitField = FwwPatches.FindField(umType, "unit");
        var getUnitData = FwwPatches.FindMethod(udbiType, "getUnitData", p => p.Count == 0);

        EditBody(createUnit, (body, il) =>
        {
            var setupCall = body.Instructions.FirstOrDefault(
                ins => (ins.OpCode == OpCodes.Call || ins.OpCode == OpCodes.Callvirt)
                    && ins.Operand is MethodReference mr && mr.Name == "setupMaterial" && mr.Parameters.Count == 2)
                ?? throw new InvalidOperationException("UpgradesPlatformUnit.createUnit: setupMaterial(1, true) call not found");

            // Preceding instructions: ldloc unitMain; ldc.i4.1; ldc.i4.1; callvirt setupMaterial
            var ldUm = setupCall.Previous!.Previous!.Previous!;
            if (ldUm.OpCode != OpCodes.Ldloc)
                throw new InvalidOperationException($"UpgradesPlatformUnit.createUnit: expected Ldloc for unitMain, got {ldUm.OpCode}");
            var varUm = (VariableDefinition)ldUm.Operand;

            var lblSkip = il.Create(OpCodes.Nop);
            var seq = new Instruction[]
            {
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, typeField),
                il.Create(OpCodes.Brtrue, lblSkip), // UnitDataBranchType.Unit == 0
                il.Create(OpCodes.Ldloc, varUm),
                il.Create(OpCodes.Ldarg_0),
                il.Create(OpCodes.Ldfld, itemField),
                il.Create(OpCodes.Callvirt, getUnitData),
                il.Create(OpCodes.Stfld, unitField),
                lblSkip,
            };
            foreach (var ins in seq)
                il.InsertBefore(ldUm, ins);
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

        // Replace cartoon 2.0x TweenScale bounce with 0ms 1.0x fixed scale + 120ms edge corona pulse on uiPoint!
        var body = new MethodBody(setText) { InitLocals = true };
        var locStr = new VariableDefinition(module.TypeSystem.String);
        body.Variables.Add(locStr);
        var il = body.GetILProcessor();

        var lblRet = il.Create(OpCodes.Ret);
        var lblAssignText = il.Create(OpCodes.Nop);

        // if (value < 0) return;
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Blt, lblRet));

        // string s = value.ToString();
        il.Append(il.Create(OpCodes.Ldarga_S, setText.Parameters[0]));
        il.Append(il.Create(OpCodes.Call, vrefs.Int32ToString));
        il.Append(il.Create(OpCodes.Stloc, locStr));

        // if (this.uiLabel.text != s && this.uiPoint != null) TweenColor.Begin(this.uiPoint.gameObject, 0.12f, Players.getEclipseColor(this.playerId));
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

        // this.uiLabel.text = s;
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

        // 1. Window.lockProcedure(bool): 500ms Color32(0,0,0,127) -> 240ms Smoked Obsidian #0D0E11C8 Color32(13, 14, 17, 200)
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

        // 2. Window.show(float, bool) & Window.hide() & Window/$_doContentTween$1422/$.MoveNext: 0.5f -> 0.24f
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

        // Count preceding sibling Transforms on parent -> return Mathf.Min(count, 6) * 0.035f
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

            // Replace each `Pop` right after TweenScale.Begin / TweenPosition.Begin with `.delay = self.getStaggerDelay()`!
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

        // Transform tr = this.upgrades[slotIndex].container;
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldfld, upgradesField));
        il.Append(il.Create(OpCodes.Ldarg_1));
        il.Append(il.Create(OpCodes.Ldelem_Ref));
        il.Append(il.Create(OpCodes.Ldfld, containerField));
        il.Append(il.Create(OpCodes.Stloc, locTr));

        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brfalse, lblRet));

        // Safety: only scale non-UIWidget container Transforms!
        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Ldtoken, vrefs.UIWidgetType));
        il.Append(il.Create(OpCodes.Call, vrefs.TypeGetTypeFromHandle));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetComponentByType));
        il.Append(il.Create(OpCodes.Call, vrefs.UnityObjectOpImplicit));
        il.Append(il.Create(OpCodes.Brtrue, lblRet));

        // tr.localScale = new Vector3(0.94f, 0.94f, 1.0f);
        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.94f));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.94f));
        il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
        il.Append(il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));

        // TweenScale ts = TweenScale.Begin(tr.gameObject, 0.18f, new Vector3(1f, 1f, 1f)); ts.delay = slotIndex * 0.035f;
        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.ComponentGetGameObject));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.18f));
        il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
        il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
        il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
        il.Append(il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3));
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
            // Find `this.show()` inside the `for (int j = 0; j < upgrades.Length; j++)` loop and append `this.applyUpgradeStagger(j)`!
            var showCall = body.Instructions.FirstOrDefault(
                ins => (ins.OpCode == OpCodes.Call || ins.OpCode == OpCodes.Callvirt)
                    && ins.Operand is MethodReference mr && mr.Name == "show" && mr.DeclaringType.Name == "UnitButton")
                ?? throw new InvalidOperationException("UnitButton.showUpgrades: this.show() call not found");

            // Find loop index local `j` from `startUpgrade(j)` right above `show()`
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

        // tr.position = new Vector3(worldPos.x, worldPos.y + 0.16f, worldPos.z);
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

        // tr.localEulerAngles = new Vector3(0f, 0f, 0f);
        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.0f));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.0f));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.0f));
        il.Append(il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalEulerAngles));

        // d0 = rad * 1.65f; d1 = rad * 2.0f;
        il.Append(il.Create(OpCodes.Ldloc, locRad));
        il.Append(il.Create(OpCodes.Ldc_R4, 1.65f));
        il.Append(il.Create(OpCodes.Mul));
        il.Append(il.Create(OpCodes.Stloc, locD0));
        il.Append(il.Create(OpCodes.Ldloc, locRad));
        il.Append(il.Create(OpCodes.Ldc_R4, 2.0f));
        il.Append(il.Create(OpCodes.Mul));
        il.Append(il.Create(OpCodes.Stloc, locD1));

        // tr.localScale = new Vector3(d0, 1f, d0);
        il.Append(il.Create(OpCodes.Ldloc, locTr));
        il.Append(il.Create(OpCodes.Ldloc, locD0));
        il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
        il.Append(il.Create(OpCodes.Ldloc, locD0));
        il.Append(il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3));
        il.Append(il.Create(OpCodes.Callvirt, vrefs.TransformSetLocalScale));

        // TweenScale.Begin(go, 0.40f, new Vector3(d1, 1f, d1));
        il.Append(il.Create(OpCodes.Ldloc, locGo));
        il.Append(il.Create(OpCodes.Ldc_R4, 0.40f));
        il.Append(il.Create(OpCodes.Ldloc, locD1));
        il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
        il.Append(il.Create(OpCodes.Ldloc, locD1));
        il.Append(il.Create(OpCodes.Newobj, vrefs.Vector3Ctor3));
        il.Append(il.Create(OpCodes.Call, vrefs.TweenScaleBegin));
        il.Append(il.Create(OpCodes.Pop));

        // UnityEngine.Object.Destroy(go, 0.85f);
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
        MethodDefinition spawnRune,
        MethodDefinition onTelegraph)
    {
        // 1. NeutralBotAnimationKill.OnCondition(): immediate telegraph when trap triggered
        var nbakType = FwwPatches.FindType(module, "NeutralBotAnimationKill");
        var nbakCond = FwwPatches.FindMethod(nbakType, "OnCondition", p => p.Count == 0);
        EditBody(nbakCond, (body, il) =>
        {
            var first = body.Instructions[0];
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Callvirt, onTelegraph));
        });

        // 2. NeutralBotTrigger.OnTrigger(): 0.40s silver-ash rune warning at trigger proximity circle
        var nbtType = FwwPatches.FindType(module, "NeutralBotTrigger");
        var checkRadField = FwwPatches.FindField(nbtType, "checkRadius");
        var nbtOnTrig = FwwPatches.FindMethod(nbtType, "OnTrigger", p => p.Count == 0);
        EditBody(nbtOnTrig, (body, il) =>
        {
            var botCall = body.Instructions.FirstOrDefault(
                ins => (ins.OpCode == OpCodes.Call || ins.OpCode == OpCodes.Callvirt)
                    && ins.Operand is MethodReference mr && mr.Name == "OnTrigger" && mr.DeclaringType.Name == "NeutralBot")
                ?? throw new InvalidOperationException("NeutralBotTrigger.OnTrigger: bot.OnTrigger call not found");

            // Insert before `ldarg.0; ldfld bot; callvirt NeutralBot::OnTrigger()`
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

        // 3. NeutralBotRadius.OnCondition(): silver-ash rune warning at boss ambush startPoint (when not initial OnStart)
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
        public TypeReference TransformType { get; }
        public MethodReference TransformGetPosition { get; }
        public MethodReference TransformSetPosition { get; }
        public MethodReference TransformSetLocalEulerAngles { get; }
        public TypeReference MaterialType { get; }
        public MethodReference UnityObjectInstantiate1 { get; }
        public MethodReference UnityObjectDestroyTimed { get; }
        public MethodReference StringConcat2 { get; }
        public MethodReference ComponentGetTransform { get; }
        public MethodReference ComponentGetGameObject { get; }
        public MethodReference ComponentGetComponentByType { get; }
        public MethodReference TransformGetParent { get; }
        public MethodReference TransformGetChildCount { get; }
        public MethodReference TransformGetChild { get; }
        public MethodReference TransformSetLocalScale { get; }
        public MethodReference UnityObjectOpImplicit { get; }
        public MethodReference UnityObjectOpEquality { get; }
        public MethodReference ResourcesLoadString { get; }
        public MethodReference TypeGetTypeFromHandle { get; }
        public MethodReference Int32ToString { get; }
        public MethodReference StringOpInequality { get; }
        public TypeReference UIWidgetType { get; }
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

            var trDef = unityMod.GetType("UnityEngine.Transform")!;
            TransformType = targetModule.ImportReference(trDef);
            TransformGetParent = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "get_parent" && m.Parameters.Count == 0));
            TransformGetChildCount = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "get_childCount" && m.Parameters.Count == 0));
            TransformGetChild = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "GetChild" && m.Parameters.Count == 1));
            TransformSetLocalScale = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "set_localScale" && m.Parameters.Count == 1));
            TransformGetPosition = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "get_position" && m.Parameters.Count == 0));
            TransformSetPosition = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "set_position" && m.Parameters.Count == 1));
            TransformSetLocalEulerAngles = targetModule.ImportReference(trDef.Methods.Single(m => m.Name == "set_localEulerAngles" && m.Parameters.Count == 1));

            var compDef = unityMod.GetType("UnityEngine.Component")!;
            ComponentGetTransform = targetModule.ImportReference(compDef.Methods.Single(m => m.Name == "get_transform" && m.Parameters.Count == 0));
            ComponentGetGameObject = targetModule.ImportReference(compDef.Methods.Single(m => m.Name == "get_gameObject" && m.Parameters.Count == 0));
            ComponentGetComponentByType = targetModule.ImportReference(
                compDef.Methods.Single(m => m.Name == "GetComponent" && !m.HasGenericParameters && m.Parameters.Count == 1 && m.Parameters[0].ParameterType.Name == "Type"));

            var uobjDef = unityMod.GetType("UnityEngine.Object")!;
            UnityObjectOpImplicit = targetModule.ImportReference(uobjDef.Methods.Single(m => m.Name == "op_Implicit" && m.Parameters.Count == 1));
            UnityObjectOpEquality = targetModule.ImportReference(uobjDef.Methods.Single(m => m.Name == "op_Equality" && m.Parameters.Count == 2));
            UnityObjectInstantiate1 = targetModule.ImportReference(uobjDef.Methods.Single(m => m.Name == "Instantiate" && !m.HasGenericParameters && m.Parameters.Count == 1));
            UnityObjectDestroyTimed = targetModule.ImportReference(uobjDef.Methods.Single(m => m.Name == "Destroy" && m.Parameters.Count == 2));

            var matDef = unityMod.GetType("UnityEngine.Material")!;
            MaterialType = targetModule.ImportReference(matDef);

            var resDef = unityMod.GetType("UnityEngine.Resources")!;
            ResourcesLoadString = targetModule.ImportReference(
                resDef.Methods.Single(m => m.Name == "Load" && !m.HasGenericParameters && m.Parameters.Count == 1 && m.Parameters[0].ParameterType.Name == "String"));

            var sysTypeDef = mscorlibMod.GetType("System.Type")!;
            TypeGetTypeFromHandle = targetModule.ImportReference(sysTypeDef.Methods.Single(m => m.Name == "GetTypeFromHandle" && m.Parameters.Count == 1));

            var intDef = mscorlibMod.GetType("System.Int32")!;
            Int32ToString = targetModule.ImportReference(intDef.Methods.Single(m => m.Name == "ToString" && m.Parameters.Count == 0));

            var strDef = mscorlibMod.GetType("System.String")!;
            StringOpInequality = targetModule.ImportReference(strDef.Methods.Single(m => m.Name == "op_Inequality" && m.Parameters.Count == 2));
            StringConcat2 = targetModule.ImportReference(strDef.Methods.Single(m => m.Name == "Concat" && m.Parameters.Count == 2 && m.Parameters[0].ParameterType.Name == "String" && m.Parameters[1].ParameterType.Name == "String"));

            var uiWidgetDef = fpMod.GetType("UIWidget")!;
            UIWidgetType = targetModule.ImportReference(uiWidgetDef);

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
