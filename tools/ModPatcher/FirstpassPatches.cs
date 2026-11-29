using Mono.Cecil;
using Mono.Cecil.Cil;
using Mono.Cecil.Rocks;

namespace ModPatcher;

/// <summary>
/// Verified root-cause bugfixes for Assembly-CSharp-firstpass.dll (Unity 4 / Mono 2.0).
/// Every cross-assembly reference is imported strictly from Unity 4's mscorlib / UnityEngine DLLs.
/// Zero gameplay balance or Bot AI changes.
/// </summary>
internal static class FirstpassPatches
{
    public static List<string> ApplyProfile(ModuleDefinition module, ModProfile profile)
    {
        var patched = new List<string>();
        var fixes = profile.BugFixes;

        if (fixes.OfflineServicesAndSlots)
        {
            PatchMEServicePingInternet(module);
            patched.Add("MEService.Instance.pingInternet");

            PatchMEServiceRegisterUserIterator(module);
            patched.Add("MEService.Instance.<_registerUser>c__Iterator2.MoveNext");

            PatchMEServiceServiceInit(module);
            patched.Add("MEService.Service.Init");

            PatchMEServiceAddLogEvent(module);
            patched.Add("MEService.Service.AddLogEvent");

            PatchMEServiceMiscCheckAnswer(module);
            patched.Add("MEService.Misc.CheckAnswer");

            PatchMEServiceSlotsAddSlotRaw(module);
            patched.Add("MEService.User+Slots.addSlotRaw");

            PatchMEServiceSlotsGetSlots(module);
            patched.Add("MEService.User+Slots.getSlots");
        }

        if (fixes.PlayerPrefsAndPooling)
        {
            PatchPlayerPrefsExtDeleteAll(module);
            patched.Add("PlayerPrefsExt.DeleteAll");

            PatchPlayerPrefsExtThreeArgForward(module, "SetInt");
            patched.Add("PlayerPrefsExt.SetInt(3-arg)");

            PatchPlayerPrefsExtThreeArgForward(module, "SetString");
            patched.Add("PlayerPrefsExt.SetString(3-arg)");

            PatchPlayerPrefsExtThreeArgForward(module, "SetFloat");
            patched.Add("PlayerPrefsExt.SetFloat(3-arg)");

            PatchPlayerPrefsExtFourArgSaveGlobal(module, "SetString");
            patched.Add("PlayerPrefsExt.SetString(4-arg)");

            PatchPlayerPrefsExtFourArgSaveGlobal(module, "SetFloat");
            patched.Add("PlayerPrefsExt.SetFloat(4-arg)");

            PatchUnitsPullItemSetItem(module);
            patched.Add("UnitsPull+UnitsPullItem.SetItem");

            PatchUnitsPullDestroyTimed(module);
            patched.Add("UnitsPullDestroyTimed.Start->OnEnable");
            patched.Add("UnitsPullDestroyTimed.destroy");

            PatchNetworkSolutionRpcCache(module);
            patched.Add("NetworkSolutionMain.<RPCDowncastCall>c__AnonStorey1F.<>m__1C");

            PatchGlobalEventsExtAdaptorRemove(module, "remove_OnUnitBuild", "OnUnitBuild");
            patched.Add("GlobalEventsExt.remove_OnUnitBuild");

            PatchGlobalEventsExtAdaptorRemove(module, "remove_OnUnitDie", "OnUnitDie");
            patched.Add("GlobalEventsExt.remove_OnUnitDie");
        }

        if (profile.Modules.EclipseVisualFixes)
        {
            PatchNguiEclipseKinetics(module, patched);
        }

        FwwPatches.VerifyUnity4AssemblyHygiene(module);
        return patched;
    }

    // =========================================================================
    // Group 1: Offline Services, Dead Backend & Save Slots
    // =========================================================================

    private static void PatchMEServicePingInternet(ModuleDefinition module)
    {
        var type = FwwPatches.FindTypeFull(module, "MEService.Instance");
        var method = FwwPatches.FindMethod(type, "pingInternet", p => p.Count == 0);
        var getState = FwwPatches.FindMethod(type, "get_internetState", p => p.Count == 0);
        var setState = FwwPatches.FindMethod(type, "set_internetState", p => p.Count == 1);

        // Replace dead http://me-games.com spam & WWW leak with a single one-shot transition:
        //   if (internetState == InternetState.NotChecked) internetState = InternetState.Disconnected;
        // NotChecked == 0, Connected == 1, Disconnected == 2.
        var body = new MethodBody(method) { InitLocals = false };
        var il = body.GetILProcessor();
        var ret = il.Create(OpCodes.Ret);

        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Call, getState));
        il.Append(il.Create(OpCodes.Brtrue_S, ret));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Ldc_I4_2));
        il.Append(il.Create(OpCodes.Call, setState));
        il.Append(ret);
        method.Body = body;
    }

    private static void PatchMEServiceRegisterUserIterator(ModuleDefinition module)
    {
        var instType = FwwPatches.FindTypeFull(module, "MEService.Instance");
        var iterType = instType.NestedTypes.Single(t => t.Name == "<_registerUser>c__Iterator2");
        var method = FwwPatches.FindMethod(iterType, "MoveNext", p => p.Count == 0);

        // Short-circuit all methods (SaveUserName, GetScores, CheckStoreTransaction, GetStoreItems, GetKeys)
        // directly to the local offline branch (_onRegisterUser(ResponseState.Success, null)),
        // eliminating dead http://firstwoodwar.com/me-service/* calls and shared registerUserCallback races.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            Instruction? storeCb = null;
            Instruction? localSuccess = null;

            for (int i = 0; i < ins.Count; i++)
            {
                if (ins[i].OpCode == OpCodes.Stfld && ((FieldReference)ins[i].Operand).Name == "registerUserCallback")
                {
                    storeCb = ins[i];
                }
                if (ins[i].OpCode == OpCodes.Call && ((MethodReference)ins[i].Operand).Name == "_onRegisterUser")
                {
                    // Walk back 4 instructions to `ldarg.0; ldfld <>f__this; ldc.i4.1; ldnull; call _onRegisterUser`
                    localSuccess = ins[i - 4];
                    break;
                }
            }

            if (storeCb == null || localSuccess == null)
            {
                throw new InvalidOperationException("MEService.Instance.<_registerUser>c__Iterator2.MoveNext: anchors not found");
            }

            // Verify instruction right after storeCb loads 'method'
            var afterStore = storeCb.Next!;
            if (!FwwPatches.IsLdargThis(afterStore, body)
                || afterStore.Next == null
                || afterStore.Next.OpCode != OpCodes.Ldfld
                || ((FieldReference)afterStore.Next.Operand).Name != "method")
            {
                throw new InvalidOperationException("MEService.Instance.<_registerUser>c__Iterator2.MoveNext: unexpected IL after registerUserCallback store");
            }

            // Remove everything between storeCb.Next and localSuccess (exclusive)
            while (storeCb.Next != localSuccess)
            {
                il.Remove(storeCb.Next!);
            }
        });
    }

    private static void PatchMEServiceServiceInit(ModuleDefinition module)
    {
        var type = FwwPatches.FindTypeFull(module, "MEService.Service");
        var method = FwwPatches.FindMethod(type, "Init", p => p.Count == 0);

        // Set MEService.Log.exceptionEnabled = false (prevents uncaught Exception("[ ERROR ] CODE: 1")).
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            bool patched = false;
            for (int i = 1; i < ins.Count; i++)
            {
                if (ins[i].OpCode == OpCodes.Stsfld
                    && ((FieldReference)ins[i].Operand).Name == "exceptionEnabled"
                    && FwwPatches.IsIntConst(ins[i - 1], 1))
                {
                    ins[i - 1].OpCode = OpCodes.Ldc_I4;
                    ins[i - 1].Operand = 0;
                    patched = true;
                    break;
                }
            }

            if (!patched)
            {
                throw new InvalidOperationException("MEService.Service.Init: Log.exceptionEnabled = true not found");
            }
        });
    }

    private static void PatchMEServiceAddLogEvent(ModuleDefinition module)
    {
        var serviceType = FwwPatches.FindTypeFull(module, "MEService.Service");
        var method = FwwPatches.FindMethod(serviceType, "AddLogEvent", p => p.Count == 4);
        var userField = FwwPatches.FindField(serviceType, "user");
        var userType = FwwPatches.FindTypeFull(module, "MEService.User");
        var propsField = FwwPatches.FindField(userType, "properties");
        var propsType = userType.NestedTypes.Single(t => t.Name == "Properties");
        var calcValue = FwwPatches.FindMethod(propsType, "calcValue", p => p.Count == 4);

        // Replace unbounded 6-key-per-write MEService.event.* PlayerPrefs + offlineLogs leak
        // with direct property update: Service.user.properties.calcValue(slotId, key, type, value);
        var body = new MethodBody(method) { InitLocals = false };
        var il = body.GetILProcessor();
        il.Append(il.Create(OpCodes.Ldsfld, userField));
        il.Append(il.Create(OpCodes.Ldfld, propsField));
        il.Append(il.Create(OpCodes.Ldarg_0)); // uint slotId
        il.Append(il.Create(OpCodes.Ldarg_1)); // string key
        il.Append(il.Create(OpCodes.Ldarg_3)); // string type
        il.Append(il.Create(OpCodes.Ldarg_2)); // double value
        il.Append(il.Create(OpCodes.Callvirt, calcValue));
        il.Append(il.Create(OpCodes.Pop));
        il.Append(il.Create(OpCodes.Ret));
        method.Body = body;
    }

    private static void PatchMEServiceMiscCheckAnswer(ModuleDefinition module)
    {
        var type = FwwPatches.FindTypeFull(module, "MEService.Misc");
        var method = FwwPatches.FindMethod(type, "CheckAnswer", p => p.Count == 1);

        // Guard against null or single-line responses (array == null || array.Length < 2 -> return false).
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            Instruction? stlocArr = null;
            Instruction? retFalse = null;

            for (int i = 0; i < ins.Count; i++)
            {
                if (stlocArr == null
                    && ins[i].OpCode == OpCodes.Callvirt
                    && ((MethodReference)ins[i].Operand).Name == "Split"
                    && i + 1 < ins.Count
                    && ins[i + 1].OpCode == OpCodes.Stloc)
                {
                    stlocArr = ins[i + 1];
                }
                if (FwwPatches.IsIntConst(ins[i], 0) && i + 1 < ins.Count && ins[i + 1].OpCode == OpCodes.Ret)
                {
                    retFalse = ins[i];
                }
            }

            if (stlocArr == null || retFalse == null)
            {
                throw new InvalidOperationException("MEService.Misc.CheckAnswer: Split/stloc or retFalse anchor not found");
            }

            var arrVar = (VariableDefinition)stlocArr.Operand;
            var afterStore = stlocArr.Next!;

            // Guard null arg0 before Split as well
            var first = ins[0];
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Brfalse, retFalse));

            // Guard array == null || array.Length < 2
            il.InsertBefore(afterStore, il.Create(OpCodes.Ldloc, arrVar));
            il.InsertBefore(afterStore, il.Create(OpCodes.Brfalse, retFalse));
            il.InsertBefore(afterStore, il.Create(OpCodes.Ldloc, arrVar));
            il.InsertBefore(afterStore, il.Create(OpCodes.Ldlen));
            il.InsertBefore(afterStore, il.Create(OpCodes.Conv_I4));
            il.InsertBefore(afterStore, il.Create(OpCodes.Ldc_I4_2));
            il.InsertBefore(afterStore, il.Create(OpCodes.Blt, retFalse));
        });
    }

    private static void PatchMEServiceSlotsAddSlotRaw(ModuleDefinition module)
    {
        var userType = FwwPatches.FindTypeFull(module, "MEService.User");
        var slotsType = userType.NestedTypes.Single(t => t.Name == "Slots");
        var method = FwwPatches.FindMethod(slotsType, "addSlotRaw", p => p.Count == 2);

        // Vanilla bug: num = GetInt("MEService.slots.count", 0) + 1; writes count=num and slots[num] (1-based!),
        // while clear() and getSlots() read 0-based slots[0..count-1].
        // Fix: idx = GetInt("MEService.slots.count", 0); SetInt("MEService.slots.count", idx + 1); write slots[idx].
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            int idxGetCount = -1;
            for (int i = 0; i <= ins.Count - 9; i++)
            {
                if (ins[i].OpCode == OpCodes.Ldstr && (string)ins[i].Operand == "MEService.slots.count"
                    && FwwPatches.IsIntConst(ins[i + 1], 0)
                    && ins[i + 2].OpCode == OpCodes.Call && ((MethodReference)ins[i + 2].Operand).Name == "GetInt"
                    && FwwPatches.IsIntConst(ins[i + 3], 1)
                    && ins[i + 4].OpCode == OpCodes.Add
                    && ins[i + 5].OpCode == OpCodes.Stloc
                    && ins[i + 6].OpCode == OpCodes.Ldstr && (string)ins[i + 6].Operand == "MEService.slots.count"
                    && ins[i + 7].OpCode == OpCodes.Ldloc
                    && ins[i + 8].OpCode == OpCodes.Call && ((MethodReference)ins[i + 8].Operand).Name == "SetInt")
                {
                    idxGetCount = i;
                    break;
                }
            }

            if (idxGetCount < 0)
            {
                throw new InvalidOperationException("MEService.User+Slots.addSlotRaw: expected count+1 pattern not found");
            }

            var setIntCall = ins[idxGetCount + 8];
            // Remove `+ 1` before stloc (indices idxGetCount+3 and idxGetCount+4)
            il.Remove(ins[idxGetCount + 4]);
            il.Remove(ins[idxGetCount + 3]);
            // Insert `+ 1` right before PlayerPrefs.SetInt("MEService.slots.count", idx + 1)
            il.InsertBefore(setIntCall, il.Create(OpCodes.Ldc_I4_1));
            il.InsertBefore(setIntCall, il.Create(OpCodes.Add));
        });
    }

    private static void PatchMEServiceSlotsGetSlots(ModuleDefinition module)
    {
        var userType = FwwPatches.FindTypeFull(module, "MEService.User");
        var slotsType = userType.NestedTypes.Single(t => t.Name == "Slots");
        var slotType = userType.NestedTypes.Single(t => t.Name == "Slot");
        var slotsField = FwwPatches.FindField(slotsType, "slots");
        var slotCtor = FwwPatches.FindMethod(slotType, ".ctor", p => p.Count == 2);
        var method = FwwPatches.FindMethod(slotsType, "getSlots", p => p.Count == 0);

        // Reuse the exact Dictionary<int, Slot>.set_Item MethodReference already in addSlotRaw!
        var addSlotRaw = FwwPatches.FindMethod(slotsType, "addSlotRaw", p => p.Count == 2);
        var dictSetItem = addSlotRaw.Body.Instructions
            .Where(i => i.OpCode == OpCodes.Callvirt && i.Operand is MethodReference mr && mr.Name == "set_Item")
            .Select(i => (MethodReference)i.Operand)
            .FirstOrDefault()
            ?? throw new InvalidOperationException("MEService.User+Slots.getSlots: Dictionary.set_Item reference not found in addSlotRaw");

        // Replace `this.addSlotRaw(id, value);` inside getSlots() loop with:
        //   this.slots[id] = new Slot((uint)id, value);
        // Eliminates PlayerPrefs write and MEService.slots.count inflation on every restart.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            int idxCall = -1;
            for (int i = 3; i < ins.Count - 1; i++)
            {
                if (ins[i].OpCode == OpCodes.Call
                    && ((MethodReference)ins[i].Operand).Name == "addSlotRaw"
                    && ins[i + 1].OpCode == OpCodes.Pop
                    && FwwPatches.IsLdargThis(ins[i - 3], body)
                    && ins[i - 2].OpCode == OpCodes.Ldloc
                    && ins[i - 1].OpCode == OpCodes.Ldloc)
                {
                    idxCall = i;
                    break;
                }
            }

            if (idxCall < 0)
            {
                throw new InvalidOperationException("MEService.User+Slots.getSlots: addSlotRaw call pattern not found");
            }

            var ldId = (VariableDefinition)ins[idxCall - 2].Operand;
            var ldVal = (VariableDefinition)ins[idxCall - 1].Operand;
            var afterPop = ins[idxCall + 2];

            // Remove ldarg.0; ldloc id; ldloc val; call addSlotRaw; pop
            for (int k = 0; k < 5; k++)
            {
                il.Remove(ins[idxCall - 3]);
            }

            il.InsertBefore(afterPop, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(afterPop, il.Create(OpCodes.Ldfld, slotsField));
            il.InsertBefore(afterPop, il.Create(OpCodes.Ldloc, ldId));
            il.InsertBefore(afterPop, il.Create(OpCodes.Ldloc, ldId));
            il.InsertBefore(afterPop, il.Create(OpCodes.Ldloc, ldVal));
            il.InsertBefore(afterPop, il.Create(OpCodes.Newobj, slotCtor));
            il.InsertBefore(afterPop, il.Create(OpCodes.Callvirt, dictSetItem));
        });
    }

    // =========================================================================
    // Group 2: PlayerPrefsExt, UnitsPull, NetworkSolution RPC Cache & Static Events
    // =========================================================================

    private static void PatchPlayerPrefsExtDeleteAll(ModuleDefinition module)
    {
        var type = FwwPatches.FindType(module, "PlayerPrefsExt");
        var method = FwwPatches.FindMethod(type, "DeleteAll", p => p.Count == 0);
        var intCache = FwwPatches.FindField(type, "intCache");
        var stringCache = FwwPatches.FindField(type, "stringCache");
        var floatCache = FwwPatches.FindField(type, "floatCache");

        var mscorlib = ResolveAssembly(module, "mscorlib");
        var dictDef = mscorlib.MainModule.GetType("System.Collections.Generic.Dictionary`2")
            ?? throw new InvalidOperationException("Dictionary`2 not found in Unity 4 mscorlib");
        var clearDef = dictDef.Methods.Single(m => m.Name == "Clear" && m.Parameters.Count == 0);

        MethodReference MakeClearRef(FieldDefinition cacheField)
        {
            var git = (GenericInstanceType)cacheField.FieldType;
            var mr = new MethodReference("Clear", module.TypeSystem.Void, git) { HasThis = true };
            return module.ImportReference(mr);
        }

        var clearInt = MakeClearRef(intCache);
        var clearStr = MakeClearRef(stringCache);
        var clearFlt = MakeClearRef(floatCache);

        FwwPatches.EditBody(method, (body, il) =>
        {
            var ret = body.Instructions[body.Instructions.Count - 1];
            if (ret.OpCode != OpCodes.Ret)
            {
                throw new InvalidOperationException("PlayerPrefsExt.DeleteAll: expected final ret");
            }

            il.InsertBefore(ret, il.Create(OpCodes.Ldsfld, intCache));
            il.InsertBefore(ret, il.Create(OpCodes.Callvirt, clearInt));
            il.InsertBefore(ret, il.Create(OpCodes.Ldsfld, stringCache));
            il.InsertBefore(ret, il.Create(OpCodes.Callvirt, clearStr));
            il.InsertBefore(ret, il.Create(OpCodes.Ldsfld, floatCache));
            il.InsertBefore(ret, il.Create(OpCodes.Callvirt, clearFlt));
        });
    }

    private static void PatchPlayerPrefsExtThreeArgForward(ModuleDefinition module, string methodName)
    {
        var type = FwwPatches.FindType(module, "PlayerPrefsExt");
        var method = FwwPatches.FindMethod(type, methodName, p => p.Count == 3);

        // Vanilla bug: SetInt/SetString/SetFloat(key, val, type) ignores arg2 and passes constant 2 (SaveGlobalAndSendEvent).
        // Fix: replace ldc.i4 2 with ldarg.2 (pass caller's SetType through).
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            if (ins.Count != 6
                || !FwwPatches.IsIntConst(ins[2], 2)
                || !FwwPatches.IsIntConst(ins[3], 1)
                || ins[4].OpCode != OpCodes.Call
                || ((MethodReference)ins[4].Operand).Name != methodName)
            {
                throw new InvalidOperationException($"PlayerPrefsExt.{methodName}(3-arg): unexpected vanilla IL");
            }

            ins[2].OpCode = OpCodes.Ldarg;
            ins[2].Operand = method.Parameters[2];
        });
    }

    private static void PatchPlayerPrefsExtFourArgSaveGlobal(ModuleDefinition module, string methodName)
    {
        var type = FwwPatches.FindType(module, "PlayerPrefsExt");
        var method = FwwPatches.FindMethod(type, methodName, p => p.Count == 4);

        // Vanilla bug in 4-arg SetString & SetFloat:
        //   if (type == SaveCacheAndSendEvent (3) || type == SaveGlobalAndSendEvent (2)) PlayerPrefs.Set...
        // Fix: check SaveGlobal (0) instead of SaveCacheAndSendEvent (3), matching SetInt.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            bool patched = false;
            for (int i = 0; i <= ins.Count - 9; i++)
            {
                if (ins[i].OpCode == OpCodes.Ldarg && ReferenceEquals(ins[i].Operand, method.Parameters[2])
                    && FwwPatches.IsIntConst(ins[i + 1], 3)
                    && ins[i + 2].OpCode == OpCodes.Beq
                    && ins[i + 3].OpCode == OpCodes.Ldarg && ReferenceEquals(ins[i + 3].Operand, method.Parameters[2])
                    && FwwPatches.IsIntConst(ins[i + 4], 2)
                    && ins[i + 5].OpCode == OpCodes.Bne_Un
                    && ins[i + 8].OpCode == OpCodes.Call && ((MethodReference)ins[i + 8].Operand).Name == methodName)
                {
                    ins[i + 1].OpCode = OpCodes.Ldc_I4;
                    ins[i + 1].Operand = 0;
                    patched = true;
                    break;
                }
            }

            if (!patched)
            {
                throw new InvalidOperationException($"PlayerPrefsExt.{methodName}(4-arg): expected SaveCacheAndSendEvent persistence bug pattern not found");
            }
        });
    }

    private static void PatchUnitsPullItemSetItem(ModuleDefinition module)
    {
        var pullType = FwwPatches.FindType(module, "UnitsPull");
        var itemType = pullType.NestedTypes.Single(t => t.Name == "UnitsPullItem");
        var method = FwwPatches.FindMethod(itemType, "SetItem", p => p.Count == 1);

        var opEq = method.Body.Instructions
            .Where(i => i.OpCode == OpCodes.Call && i.Operand is MethodReference mr && mr.Name == "op_Equality")
            .Select(i => (MethodReference)i.Operand)
            .FirstOrDefault()
            ?? throw new InvalidOperationException("UnitsPullItem.SetItem: UnityEngine.Object.op_Equality reference not found");

        // Guard: if (g == null) return;
        FwwPatches.EditBody(method, (body, il) =>
        {
            var first = body.Instructions[0];
            var ret = body.Instructions[body.Instructions.Count - 1];
            if (ret.OpCode != OpCodes.Ret)
            {
                throw new InvalidOperationException("UnitsPullItem.SetItem: expected final ret");
            }

            il.InsertBefore(first, il.Create(OpCodes.Ldarg, method.Parameters[0]));
            il.InsertBefore(first, il.Create(OpCodes.Ldnull));
            il.InsertBefore(first, il.Create(OpCodes.Call, opEq));
            il.InsertBefore(first, il.Create(OpCodes.Brtrue, ret));
        });
    }

    private static void PatchUnitsPullDestroyTimed(ModuleDefinition module)
    {
        var type = FwwPatches.FindType(module, "UnitsPullDestroyTimed");
        var startMethod = FwwPatches.FindMethod(type, "Start", p => p.Count == 0);
        var destroyMethod = FwwPatches.FindMethod(type, "destroy", p => p.Count == 1);

        // 1. Rename Start() -> OnEnable() so autoDestruct runs on EVERY pool recycle (not just first instantiation).
        startMethod.Name = "OnEnable";

        // 2. In destroy(float time), call CancelInvoke("_destroy") before Invoke("_destroy", time)
        //    so recycled objects or explicit duration overrides never collide with leftover timers.
        var unityEngine = ResolveAssembly(module, "UnityEngine");
        var monoType = unityEngine.MainModule.GetType("UnityEngine.MonoBehaviour")
            ?? throw new InvalidOperationException("UnityEngine.MonoBehaviour not found");
        var cancelInvoke = module.ImportReference(
            monoType.Methods.Single(m => m.Name == "CancelInvoke" && m.Parameters.Count == 1 && m.Parameters[0].ParameterType.Name == "String"));

        FwwPatches.EditBody(destroyMethod, (body, il) =>
        {
            var first = body.Instructions[0];
            il.InsertBefore(first, il.Create(OpCodes.Ldarg_0));
            il.InsertBefore(first, il.Create(OpCodes.Ldstr, "_destroy"));
            il.InsertBefore(first, il.Create(OpCodes.Call, cancelInvoke));
        });
    }

    private static void PatchNetworkSolutionRpcCache(ModuleDefinition module)
    {
        var nsType = FwwPatches.FindType(module, "NetworkSolutionMain");
        var closureType = nsType.NestedTypes.Single(t => t.Name == "<RPCDowncastCall>c__AnonStorey1F");
        var method = FwwPatches.FindMethod(closureType, "<>m__1C", p => p.Count == 0);

        // Remove the stray `list = null;` right after reading monoRPCMethodsCache[type]
        // (IL_00b2: ldnull; IL_00b3: stloc.s 9), restoring the RPC reflection cache.
        FwwPatches.EditBody(method, (body, il) =>
        {
            var ins = body.Instructions;
            bool patched = false;
            for (int i = 2; i < ins.Count - 3; i++)
            {
                if (ins[i - 2].OpCode == OpCodes.Callvirt && ((MethodReference)ins[i - 2].Operand).Name == "get_Item"
                    && ins[i - 1].OpCode == OpCodes.Stloc
                    && ins[i].OpCode == OpCodes.Ldnull
                    && ins[i + 1].OpCode == OpCodes.Stloc
                    && ReferenceEquals(ins[i - 1].Operand, ins[i + 1].Operand)
                    && ins[i + 2].OpCode == OpCodes.Ldloc
                    && ReferenceEquals(ins[i + 2].Operand, ins[i + 1].Operand)
                    && ins[i + 3].OpCode == OpCodes.Brtrue)
                {
                    // Replace with NOPs so any brfalse targeting ins[i] stays valid cleanly.
                    ins[i].OpCode = OpCodes.Nop;
                    ins[i].Operand = null;
                    ins[i + 1].OpCode = OpCodes.Nop;
                    ins[i + 1].Operand = null;
                    patched = true;
                    break;
                }
            }

            if (!patched)
            {
                throw new InvalidOperationException("NetworkSolutionMain.<RPCDowncastCall>c__AnonStorey1F.<>m__1C: `list = null` cache-defeat pattern not found");
            }
        });
    }

    private static void PatchGlobalEventsExtAdaptorRemove(ModuleDefinition module, string removeMethodName, string eventFieldName)
    {
        var type = FwwPatches.FindType(module, "GlobalEventsExt");
        var method = FwwPatches.FindMethod(type, removeMethodName, p => p.Count == 1);
        var evField = FwwPatches.FindField(type, eventFieldName);
        var handlerType = evField.FieldType;

        var mscorlib = ResolveAssembly(module, "mscorlib");
        var mMod = mscorlib.MainModule;
        var delegateType = mMod.GetType("System.Delegate")!;
        var objType = mMod.GetType("System.Object")!;
        var sysType = mMod.GetType("System.Type")!;
        var fieldInfoType = mMod.GetType("System.Reflection.FieldInfo")!;

        var delegateRemove = module.ImportReference(delegateType.Methods.Single(m => m.Name == "Remove" && m.Parameters.Count == 2));
        var delegateGetTarget = module.ImportReference(delegateType.Methods.Single(m => m.Name == "get_Target" && m.Parameters.Count == 0));
        var delegateGetInvList = module.ImportReference(delegateType.Methods.Single(m => m.Name == "GetInvocationList" && m.Parameters.Count == 0));
        var objGetType = module.ImportReference(objType.Methods.Single(m => m.Name == "GetType" && m.Parameters.Count == 0));
        var objEquals = module.ImportReference(objType.Methods.Single(m => m.Name == "Equals" && m.Parameters.Count == 1));
        var typeGetField = module.ImportReference(sysType.Methods.Single(m => m.Name == "GetField" && m.Parameters.Count == 2
            && m.Parameters[0].ParameterType.Name == "String" && m.Parameters[1].ParameterType.Name == "BindingFlags"));
        var fieldGetValue = module.ImportReference(fieldInfoType.Methods.Single(m => m.Name == "GetValue" && m.Parameters.Count == 1));

        var delegateRef = module.ImportReference(delegateType);
        var delegateArrRef = new ArrayType(delegateRef);
        var fieldInfoRef = module.ImportReference(fieldInfoType);

        // Fix UnityScript/Boo .Adapt() static event leak for App, BuildingMain (castles + towers), and ComputerBotEvents:
        // 1. Fast path: standard Delegate.Remove; if reference changed, store & return.
        // 2. Fallback: unwrap Boo adaptor's `$from` delegate field (BindingFlags = 52: Instance|Public|NonPublic),
        //    locate the subscribed adaptor wrapping the equal `$from` delegate, and remove that exact delegate.
        var body = new MethodBody(method) { InitLocals = true };
        var vCur = new VariableDefinition(handlerType);
        var vRes = new VariableDefinition(delegateRef);
        var vValTarget = new VariableDefinition(module.TypeSystem.Object);
        var vField = new VariableDefinition(fieldInfoRef);
        var vValFrom = new VariableDefinition(module.TypeSystem.Object);
        var vList = new VariableDefinition(delegateArrRef);
        var vIdx = new VariableDefinition(module.TypeSystem.Int32);
        var vEntry = new VariableDefinition(delegateRef);
        var vEntryTarget = new VariableDefinition(module.TypeSystem.Object);
        var vEntryFrom = new VariableDefinition(module.TypeSystem.Object);

        body.Variables.Add(vCur);
        body.Variables.Add(vRes);
        body.Variables.Add(vValTarget);
        body.Variables.Add(vField);
        body.Variables.Add(vValFrom);
        body.Variables.Add(vList);
        body.Variables.Add(vIdx);
        body.Variables.Add(vEntry);
        body.Variables.Add(vEntryTarget);
        body.Variables.Add(vEntryFrom);

        var il = body.GetILProcessor();
        var ret = il.Create(OpCodes.Ret);
        var tryAdaptor = il.Create(OpCodes.Ldarg_0);
        var loopCheck = il.Create(OpCodes.Ldloc, vIdx);
        var loopBody = il.Create(OpCodes.Ldloc, vList);
        var loopNext = il.Create(OpCodes.Ldloc, vIdx);

        // cur = evField; if (cur == null || value == null) return;
        il.Append(il.Create(OpCodes.Ldsfld, evField));
        il.Append(il.Create(OpCodes.Stloc, vCur));
        il.Append(il.Create(OpCodes.Ldloc, vCur));
        il.Append(il.Create(OpCodes.Brfalse, ret));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Brfalse, ret));

        // res = Delegate.Remove(cur, value);
        il.Append(il.Create(OpCodes.Ldloc, vCur));
        il.Append(il.Create(OpCodes.Ldarg_0));
        il.Append(il.Create(OpCodes.Call, delegateRemove));
        il.Append(il.Create(OpCodes.Stloc, vRes));

        // if ((object)res == (object)cur) goto tryAdaptor;
        il.Append(il.Create(OpCodes.Ldloc, vRes));
        il.Append(il.Create(OpCodes.Ldloc, vCur));
        il.Append(il.Create(OpCodes.Beq, tryAdaptor));

        // evField = (Handler)res; return;
        il.Append(il.Create(OpCodes.Ldloc, vRes));
        il.Append(il.Create(OpCodes.Castclass, handlerType));
        il.Append(il.Create(OpCodes.Stsfld, evField));
        il.Append(il.Create(OpCodes.Ret));

        // tryAdaptor:
        // valTarget = value.Target; if (valTarget == null) return;
        il.Append(tryAdaptor);
        il.Append(il.Create(OpCodes.Callvirt, delegateGetTarget));
        il.Append(il.Create(OpCodes.Stloc, vValTarget));
        il.Append(il.Create(OpCodes.Ldloc, vValTarget));
        il.Append(il.Create(OpCodes.Brfalse, ret));

        // field = valTarget.GetType().GetField("$from", 52); if (field == null) return;
        il.Append(il.Create(OpCodes.Ldloc, vValTarget));
        il.Append(il.Create(OpCodes.Callvirt, objGetType));
        il.Append(il.Create(OpCodes.Ldstr, "$from"));
        il.Append(il.Create(OpCodes.Ldc_I4, 52));
        il.Append(il.Create(OpCodes.Callvirt, typeGetField));
        il.Append(il.Create(OpCodes.Stloc, vField));
        il.Append(il.Create(OpCodes.Ldloc, vField));
        il.Append(il.Create(OpCodes.Brfalse, ret));

        // valFrom = field.GetValue(valTarget); if (valFrom == null) return;
        il.Append(il.Create(OpCodes.Ldloc, vField));
        il.Append(il.Create(OpCodes.Ldloc, vValTarget));
        il.Append(il.Create(OpCodes.Callvirt, fieldGetValue));
        il.Append(il.Create(OpCodes.Stloc, vValFrom));
        il.Append(il.Create(OpCodes.Ldloc, vValFrom));
        il.Append(il.Create(OpCodes.Brfalse, ret));

        // list = cur.GetInvocationList(); i = 0; goto loopCheck;
        il.Append(il.Create(OpCodes.Ldloc, vCur));
        il.Append(il.Create(OpCodes.Callvirt, delegateGetInvList));
        il.Append(il.Create(OpCodes.Stloc, vList));
        il.Append(il.Create(OpCodes.Ldc_I4_0));
        il.Append(il.Create(OpCodes.Stloc, vIdx));
        il.Append(il.Create(OpCodes.Br, loopCheck));

        // loopBody:
        // entry = list[i]; if (entry == null) goto loopNext;
        il.Append(loopBody);
        il.Append(il.Create(OpCodes.Ldloc, vIdx));
        il.Append(il.Create(OpCodes.Ldelem_Ref));
        il.Append(il.Create(OpCodes.Stloc, vEntry));
        il.Append(il.Create(OpCodes.Ldloc, vEntry));
        il.Append(il.Create(OpCodes.Brfalse, loopNext));

        // entryTarget = entry.Target; if (entryTarget == null) goto loopNext;
        il.Append(il.Create(OpCodes.Ldloc, vEntry));
        il.Append(il.Create(OpCodes.Callvirt, delegateGetTarget));
        il.Append(il.Create(OpCodes.Stloc, vEntryTarget));
        il.Append(il.Create(OpCodes.Ldloc, vEntryTarget));
        il.Append(il.Create(OpCodes.Brfalse, loopNext));

        // if (entryTarget.GetType() != valTarget.GetType()) goto loopNext;
        il.Append(il.Create(OpCodes.Ldloc, vEntryTarget));
        il.Append(il.Create(OpCodes.Callvirt, objGetType));
        il.Append(il.Create(OpCodes.Ldloc, vValTarget));
        il.Append(il.Create(OpCodes.Callvirt, objGetType));
        il.Append(il.Create(OpCodes.Bne_Un, loopNext));

        // entryFrom = field.GetValue(entryTarget); if (!valFrom.Equals(entryFrom)) goto loopNext;
        il.Append(il.Create(OpCodes.Ldloc, vField));
        il.Append(il.Create(OpCodes.Ldloc, vEntryTarget));
        il.Append(il.Create(OpCodes.Callvirt, fieldGetValue));
        il.Append(il.Create(OpCodes.Stloc, vEntryFrom));
        il.Append(il.Create(OpCodes.Ldloc, vValFrom));
        il.Append(il.Create(OpCodes.Ldloc, vEntryFrom));
        il.Append(il.Create(OpCodes.Callvirt, objEquals));
        il.Append(il.Create(OpCodes.Brfalse, loopNext));

        // evField = (Handler)Delegate.Remove(cur, entry); return;
        il.Append(il.Create(OpCodes.Ldloc, vCur));
        il.Append(il.Create(OpCodes.Ldloc, vEntry));
        il.Append(il.Create(OpCodes.Call, delegateRemove));
        il.Append(il.Create(OpCodes.Castclass, handlerType));
        il.Append(il.Create(OpCodes.Stsfld, evField));
        il.Append(il.Create(OpCodes.Ret));

        // loopNext: i++;
        il.Append(loopNext);
        il.Append(il.Create(OpCodes.Ldc_I4_1));
        il.Append(il.Create(OpCodes.Add));
        il.Append(il.Create(OpCodes.Stloc, vIdx));

        // loopCheck: if (i < list.Length) goto loopBody;
        il.Append(loopCheck);
        il.Append(il.Create(OpCodes.Ldloc, vList));
        il.Append(il.Create(OpCodes.Ldlen));
        il.Append(il.Create(OpCodes.Conv_I4));
        il.Append(il.Create(OpCodes.Blt, loopBody));

        il.Append(ret);
        body.OptimizeMacros();
        method.Body = body;
    }


    // =========================================================================
    // Group 3: KİLİT-5 NGUI Pure-Visual & Kinetic Constitution Defaults
    // =========================================================================

    private static void PatchNguiEclipseKinetics(ModuleDefinition module, List<string> patched)
    {
        var unityMod = ResolveAssembly(module, "UnityEngine").MainModule;
        var colorDef = unityMod.GetType("UnityEngine.Color")!;
        var colorCtor4 = module.ImportReference(colorDef.Methods.Single(m => m.Name == ".ctor" && m.Parameters.Count == 4));
        var vec3Def = unityMod.GetType("UnityEngine.Vector3")!;
        var vec3Ctor3 = module.ImportReference(vec3Def.Methods.Single(m => m.Name == ".ctor" && m.Parameters.Count == 3));
        var kfDef = unityMod.GetType("UnityEngine.Keyframe")!;
        var kfType = module.ImportReference(kfDef);
        var kfCtor4 = module.ImportReference(kfDef.Methods.Single(m => m.Name == ".ctor" && m.Parameters.Count == 4));
        var animCurveDef = unityMod.GetType("UnityEngine.AnimationCurve")!;
        var animCurveCtor = module.ImportReference(animCurveDef.Methods.Single(m => m.Name == ".ctor" && m.Parameters.Count == 1));
        var animCurveEval = module.ImportReference(animCurveDef.Methods.Single(m => m.Name == "Evaluate" && m.Parameters.Count == 1));
        var mathfDef = unityMod.GetType("UnityEngine.Mathf")!;
        var mathfClamp01 = module.ImportReference(mathfDef.Methods.Single(m => m.Name == "Clamp01" && m.Parameters.Count == 1));

        // 1. UIButtonColor..ctor: eliminate forbidden neon green (0.6f, 1.0f, 0.2f, 1.0f) -> Solar Gold #FFD470, pressed #FFFCE8, 70ms
        {
            var t = FwwPatches.FindTypeFull(module, "UIButtonColor");
            var ctor = FwwPatches.FindMethod(t, ".ctor", p => p.Count == 0);
            var fHover = FwwPatches.FindField(t, "hover");
            var fPressed = FwwPatches.FindField(t, "pressed");
            var fDur = FwwPatches.FindField(t, "duration");
            var baseCtor = module.ImportReference(unityMod.GetType("UnityEngine.MonoBehaviour")!.Methods.Single(m => m.Name == ".ctor" && m.Parameters.Count == 0));

            var body = new MethodBody(ctor) { InitLocals = false };
            var il = body.GetILProcessor();
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.8313726f));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.4392157f));
            il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
            il.Append(il.Create(OpCodes.Newobj, colorCtor4));
            il.Append(il.Create(OpCodes.Stfld, fHover));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.9882353f));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.9098039f));
            il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
            il.Append(il.Create(OpCodes.Newobj, colorCtor4));
            il.Append(il.Create(OpCodes.Stfld, fPressed));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.07f));
            il.Append(il.Create(OpCodes.Stfld, fDur));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Call, baseCtor));
            il.Append(il.Create(OpCodes.Ret));
            body.OptimizeMacros();
            ctor.Body = body;
            patched.Add("UIButtonColor..ctor");
        }

        // 2. UIButtonScale..ctor: hover = (1,1,1) (0% growth!), pressed = (0.94, 0.94, 1), duration = 0.07f
        {
            var t = FwwPatches.FindTypeFull(module, "UIButtonScale");
            var ctor = FwwPatches.FindMethod(t, ".ctor", p => p.Count == 0);
            var fHover = FwwPatches.FindField(t, "hover");
            var fPressed = FwwPatches.FindField(t, "pressed");
            var fDur = FwwPatches.FindField(t, "duration");
            var baseCtor = module.ImportReference(unityMod.GetType("UnityEngine.MonoBehaviour")!.Methods.Single(m => m.Name == ".ctor" && m.Parameters.Count == 0));

            var body = new MethodBody(ctor) { InitLocals = false };
            var il = body.GetILProcessor();
            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
            il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
            il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
            il.Append(il.Create(OpCodes.Newobj, vec3Ctor3));
            il.Append(il.Create(OpCodes.Stfld, fHover));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.94f));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.94f));
            il.Append(il.Create(OpCodes.Ldc_R4, 1.0f));
            il.Append(il.Create(OpCodes.Newobj, vec3Ctor3));
            il.Append(il.Create(OpCodes.Stfld, fPressed));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Ldc_R4, 0.07f));
            il.Append(il.Create(OpCodes.Stfld, fDur));

            il.Append(il.Create(OpCodes.Ldarg_0));
            il.Append(il.Create(OpCodes.Call, baseCtor));
            il.Append(il.Create(OpCodes.Ret));
            body.OptimizeMacros();
            ctor.Body = body;
            patched.Add("UIButtonScale..ctor");
        }

        // 3. SpringPanel..ctor & SpringPosition..ctor: strength = 18.0f (critical damping)
        foreach (var spName in new[] { "SpringPanel", "SpringPosition" })
        {
            var t = FwwPatches.FindTypeFull(module, spName);
            var ctor = FwwPatches.FindMethod(t, ".ctor", p => p.Count == 0);
            FwwPatches.EditBody(ctor, (body, _) =>
            {
                foreach (var ins in body.Instructions)
                {
                    if (ins.OpCode == OpCodes.Ldc_R4 && Math.Abs((float)ins.Operand - 10f) < 1e-4f)
                        ins.Operand = 18.0f;
                }
            });
            patched.Add($"{spName}..ctor");
        }

        // 4. UIDraggablePanel..ctor: momentumAmount = 22.0f
        {
            var t = FwwPatches.FindTypeFull(module, "UIDraggablePanel");
            var ctor = FwwPatches.FindMethod(t, ".ctor", p => p.Count == 0);
            FwwPatches.EditBody(ctor, (body, _) =>
            {
                foreach (var ins in body.Instructions)
                {
                    if (ins.OpCode == OpCodes.Ldc_R4 && Math.Abs((float)ins.Operand - 35f) < 1e-4f)
                        ins.Operand = 22.0f;
                }
            });
            patched.Add("UIDraggablePanel..ctor");
        }

        // 5. UITweener..ctor & UITweener.Sample: zero Bounce/Elastic overshoot, canonical EASE-CARBON-SETTLE default curve
        {
            var t = FwwPatches.FindTypeFull(module, "UITweener");
            var ctor = FwwPatches.FindMethod(t, ".ctor", p => p.Count == 0);
            var fCurve = FwwPatches.FindField(t, "animationCurve");
            var fIgnore = FwwPatches.FindField(t, "ignoreTimeScale");
            var fDur = FwwPatches.FindField(t, "duration");
            var fAmt = FwwPatches.FindField(t, "mAmountPerDelta");
            var ignoreBaseCtor = FwwPatches.FindMethod(FwwPatches.FindTypeFull(module, "IgnoreTimeScale"), ".ctor", p => p.Count == 0);

            // UITweener..ctor with EASE-CARBON-SETTLE (0,0,0,2.75) -> (1,1,0,0)
            var cBody = new MethodBody(ctor) { InitLocals = true };
            var locArr = new VariableDefinition(new ArrayType(kfType));
            cBody.Variables.Add(locArr);
            var cil = cBody.GetILProcessor();

            cil.Append(cil.Create(OpCodes.Ldc_I4_2));
            cil.Append(cil.Create(OpCodes.Newarr, kfType));
            cil.Append(cil.Create(OpCodes.Stloc, locArr));

            cil.Append(cil.Create(OpCodes.Ldloc, locArr));
            cil.Append(cil.Create(OpCodes.Ldc_I4_0));
            cil.Append(cil.Create(OpCodes.Ldelema, kfType));
            cil.Append(cil.Create(OpCodes.Ldc_R4, 0.0f));
            cil.Append(cil.Create(OpCodes.Ldc_R4, 0.0f));
            cil.Append(cil.Create(OpCodes.Ldc_R4, 0.0f));
            cil.Append(cil.Create(OpCodes.Ldc_R4, 2.75f));
            cil.Append(cil.Create(OpCodes.Call, kfCtor4));

            cil.Append(cil.Create(OpCodes.Ldloc, locArr));
            cil.Append(cil.Create(OpCodes.Ldc_I4_1));
            cil.Append(cil.Create(OpCodes.Ldelema, kfType));
            cil.Append(cil.Create(OpCodes.Ldc_R4, 1.0f));
            cil.Append(cil.Create(OpCodes.Ldc_R4, 1.0f));
            cil.Append(cil.Create(OpCodes.Ldc_R4, 0.0f));
            cil.Append(cil.Create(OpCodes.Ldc_R4, 0.0f));
            cil.Append(cil.Create(OpCodes.Call, kfCtor4));

            cil.Append(cil.Create(OpCodes.Ldarg_0));
            cil.Append(cil.Create(OpCodes.Ldloc, locArr));
            cil.Append(cil.Create(OpCodes.Newobj, animCurveCtor));
            cil.Append(cil.Create(OpCodes.Stfld, fCurve));

            cil.Append(cil.Create(OpCodes.Ldarg_0));
            cil.Append(cil.Create(OpCodes.Ldc_I4_1));
            cil.Append(cil.Create(OpCodes.Stfld, fIgnore));

            cil.Append(cil.Create(OpCodes.Ldarg_0));
            cil.Append(cil.Create(OpCodes.Ldc_R4, 1.0f));
            cil.Append(cil.Create(OpCodes.Stfld, fDur));

            cil.Append(cil.Create(OpCodes.Ldarg_0));
            cil.Append(cil.Create(OpCodes.Ldc_R4, 1.0f));
            cil.Append(cil.Create(OpCodes.Stfld, fAmt));

            cil.Append(cil.Create(OpCodes.Ldarg_0));
            cil.Append(cil.Create(OpCodes.Call, ignoreBaseCtor));
            cil.Append(cil.Create(OpCodes.Ret));
            cBody.OptimizeMacros();
            ctor.Body = cBody;
            patched.Add("UITweener..ctor");

            // UITweener.Sample(float factor, bool isFinished):
            // If method == Linear (0) && animationCurve != null -> val = Clamp01(animationCurve.Evaluate(num)) (or <= 1.03f)
            // If method != Linear (including BounceIn=4, BounceOut=5, EaseInOut=3) -> val = 1f - (1f - num)^3 (pure EASE-CARBON-SETTLE, 0% bounce!)
            var sample = FwwPatches.FindMethod(t, "Sample", p => p.Count == 2);
            var fMethod = FwwPatches.FindField(t, "method");
            var onUpdate = FwwPatches.FindMethod(t, "OnUpdate", p => p.Count == 2);

            var sBody = new MethodBody(sample) { InitLocals = true };
            var locNum = new VariableDefinition(module.TypeSystem.Single);
            var locInv = new VariableDefinition(module.TypeSystem.Single);
            sBody.Variables.Add(locNum);
            sBody.Variables.Add(locInv);
            var sil = sBody.GetILProcessor();

            var lblCubic = sil.Create(OpCodes.Nop);
            var lblCallUpdate = sil.Create(OpCodes.Nop);

            // float num = Mathf.Clamp01(factor);
            sil.Append(sil.Create(OpCodes.Ldarg_1));
            sil.Append(sil.Create(OpCodes.Call, mathfClamp01));
            sil.Append(sil.Create(OpCodes.Stloc, locNum));

            // if (this.method != Method.Linear || this.animationCurve == null) goto lblCubic;
            sil.Append(sil.Create(OpCodes.Ldarg_0));
            sil.Append(sil.Create(OpCodes.Ldfld, fMethod));
            sil.Append(sil.Create(OpCodes.Brtrue, lblCubic));
            sil.Append(sil.Create(OpCodes.Ldarg_0));
            sil.Append(sil.Create(OpCodes.Ldfld, fCurve));
            sil.Append(sil.Create(OpCodes.Brfalse, lblCubic));

            // num = this.animationCurve.Evaluate(num); goto lblCallUpdate;
            sil.Append(sil.Create(OpCodes.Ldarg_0));
            sil.Append(sil.Create(OpCodes.Ldfld, fCurve));
            sil.Append(sil.Create(OpCodes.Ldloc, locNum));
            sil.Append(sil.Create(OpCodes.Callvirt, animCurveEval));
            sil.Append(sil.Create(OpCodes.Stloc, locNum));
            sil.Append(sil.Create(OpCodes.Br, lblCallUpdate));

            // lblCubic: inv = 1f - num; num = 1f - inv * inv * inv;
            sil.Append(lblCubic);
            sil.Append(sil.Create(OpCodes.Ldc_R4, 1.0f));
            sil.Append(sil.Create(OpCodes.Ldloc, locNum));
            sil.Append(sil.Create(OpCodes.Sub));
            sil.Append(sil.Create(OpCodes.Stloc, locInv));

            sil.Append(sil.Create(OpCodes.Ldc_R4, 1.0f));
            sil.Append(sil.Create(OpCodes.Ldloc, locInv));
            sil.Append(sil.Create(OpCodes.Ldloc, locInv));
            sil.Append(sil.Create(OpCodes.Mul));
            sil.Append(sil.Create(OpCodes.Ldloc, locInv));
            sil.Append(sil.Create(OpCodes.Mul));
            sil.Append(sil.Create(OpCodes.Sub));
            sil.Append(sil.Create(OpCodes.Stloc, locNum));

            // this.OnUpdate(num, isFinished);
            sil.Append(lblCallUpdate);
            sil.Append(sil.Create(OpCodes.Ldarg_0));
            sil.Append(sil.Create(OpCodes.Ldloc, locNum));
            sil.Append(sil.Create(OpCodes.Ldarg_2));
            sil.Append(sil.Create(OpCodes.Callvirt, onUpdate));
            sil.Append(sil.Create(OpCodes.Ret));

            sBody.OptimizeMacros();
            sample.Body = sBody;
            patched.Add("UITweener.Sample");
        }
    }

    private static AssemblyDefinition ResolveAssembly(ModuleDefinition module, string name)
    {
        var aref = module.AssemblyReferences.FirstOrDefault(r => r.Name == name)
            ?? throw new InvalidOperationException($"Assembly reference '{name}' missing from {module.Name}");
        return module.AssemblyResolver.Resolve(aref);
    }
}
