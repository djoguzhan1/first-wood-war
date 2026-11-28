using System.Text.Json;
using System.Text.Json.Serialization;
using Mono.Cecil;
using Mono.Cecil.Cil;

namespace ModPatcher;

/// <summary>
/// Applies structured Mono.Cecil mod profiles (or legacy JSON patches) to Assembly-UnityScript.dll.
/// Usage (profile mode — recommended):
///   ModPatcher --profile <mod_profile.json> --refs <managed_refs_dir> <vanilla.dll> <output.dll>
/// Usage (legacy JSON patch mode):
///   ModPatcher <vanilla.dll> <output.dll> <patch.json> [...]
/// </summary>
internal static class Program
{
    private static int Main(string[] args)
    {
        if (args.Length >= 4 && args[0] == "--profile")
        {
            return RunProfileMode(args);
        }

        return RunLegacyMode(args);
    }

    private static int RunProfileMode(string[] args)
    {
        string? profilePath = null;
        string? refsDir = null;
        string target = "unityscript";
        var positional = new List<string>();

        for (int i = 0; i < args.Length; i++)
        {
            if (args[i] == "--profile" && i + 1 < args.Length)
            {
                profilePath = Path.GetFullPath(args[++i]);
            }
            else if (args[i] == "--refs" && i + 1 < args.Length)
            {
                refsDir = Path.GetFullPath(args[++i]);
            }
            else if (args[i] == "--target" && i + 1 < args.Length)
            {
                target = args[++i].ToLowerInvariant();
            }
            else
            {
                positional.Add(args[i]);
            }
        }

        if (profilePath == null || positional.Count != 2)
        {
            Console.Error.WriteLine("Usage: ModPatcher --profile <mod_profile.json> [--target unityscript|firstpass] [--refs <refs_dir>] <vanilla.dll> <output.dll>");
            return 1;
        }

        var vanillaPath = Path.GetFullPath(positional[0]);
        var outputPath = Path.GetFullPath(positional[1]);

        if (!File.Exists(vanillaPath))
        {
            Console.Error.WriteLine($"Missing vanilla DLL: {vanillaPath}");
            return 1;
        }
        if (!File.Exists(profilePath))
        {
            Console.Error.WriteLine($"Missing profile: {profilePath}");
            return 1;
        }

        var profile = JsonSerializer.Deserialize<ModProfile>(File.ReadAllText(profilePath), JsonOptions())
            ?? throw new InvalidOperationException($"Failed to parse profile: {profilePath}");

        var resolver = new DefaultAssemblyResolver();
        if (refsDir != null && Directory.Exists(refsDir))
        {
            resolver.AddSearchDirectory(refsDir);
        }
        resolver.AddSearchDirectory(Path.GetDirectoryName(vanillaPath)!);

        var reader = new ReaderParameters
        {
            ReadWrite = false,
            InMemory = true,
            AssemblyResolver = resolver,
        };

        using var asm = AssemblyDefinition.ReadAssembly(vanillaPath, reader);
        var module = asm.MainModule;

        Console.WriteLine($"Applying profile '{profile.ProfileName}' [target={target}] (nuts={profile.NutsAmount}, maxLevel={profile.MaxUnlockedLevel})");
        List<string> patched = target switch
        {
            "unityscript" => FwwPatches.ApplyProfile(module, profile),
            "firstpass" => FirstpassPatches.ApplyProfile(module, profile),
            _ => throw new InvalidOperationException($"Unknown --target '{target}'. Expected 'unityscript' or 'firstpass'."),
        };

        foreach (var item in patched)
        {
            Console.WriteLine($"  + Patched {item}");
        }

        Directory.CreateDirectory(Path.GetDirectoryName(outputPath)!);
        asm.Write(outputPath);
        Console.WriteLine($"Wrote {outputPath} ({patched.Count} patches applied)");
        return 0;
    }

    private static int RunLegacyMode(string[] args)
    {
        if (args.Length < 3)
        {
            Console.Error.WriteLine("Usage: ModPatcher <vanilla.dll> <output.dll> <patch.json> [...]");
            return 1;
        }

        var vanillaPath = Path.GetFullPath(args[0]);
        var outputPath = Path.GetFullPath(args[1]);
        var patchFiles = args.Skip(2).Select(Path.GetFullPath).ToArray();

        if (!File.Exists(vanillaPath))
        {
            Console.Error.WriteLine($"Missing vanilla DLL: {vanillaPath}");
            return 1;
        }

        var resolver = new DefaultAssemblyResolver();
        resolver.AddSearchDirectory(Path.GetDirectoryName(vanillaPath)!);

        var reader = new ReaderParameters
        {
            ReadWrite = false,
            InMemory = true,
            AssemblyResolver = resolver,
        };

        using var asm = AssemblyDefinition.ReadAssembly(vanillaPath, reader);
        var module = asm.MainModule;

        foreach (var patchFile in patchFiles)
        {
            if (!File.Exists(patchFile))
            {
                Console.Error.WriteLine($"Missing patch: {patchFile}");
                return 1;
            }

            var patch = JsonSerializer.Deserialize<PatchDefinition>(
                File.ReadAllText(patchFile),
                JsonOptions())!;

            Console.WriteLine($"Applying {Path.GetFileName(patchFile)} -> {patch.Type}.{patch.Method}");
            ApplyLegacyPatch(module, patch);
        }

        Directory.CreateDirectory(Path.GetDirectoryName(outputPath)!);
        asm.Write(outputPath);
        Console.WriteLine($"Wrote {outputPath}");
        return 0;
    }

    private static JsonSerializerOptions JsonOptions() => new()
    {
        PropertyNameCaseInsensitive = true,
        ReadCommentHandling = JsonCommentHandling.Skip,
        AllowTrailingCommas = true,
    };

    private static void ApplyLegacyPatch(ModuleDefinition module, PatchDefinition patch)
    {
        var type = module.Types.FirstOrDefault(t => t.Name == patch.Type)
            ?? throw new InvalidOperationException($"Type not found: {patch.Type}");

        var method = ResolveMethod(type, patch)
            ?? throw new InvalidOperationException($"Method not found: {patch.Type}.{patch.Method}");

        if (patch.Mode.Equals("replace", StringComparison.OrdinalIgnoreCase))
        {
            ReplaceBody(module, method, patch.Body ?? throw new InvalidOperationException("replace mode needs body"));
            return;
        }

        if (patch.Mode.Equals("prefix", StringComparison.OrdinalIgnoreCase))
        {
            var prefix = patch.Prefix ?? throw new InvalidOperationException("prefix mode needs prefix");
            PrefixBody(module, method, prefix);
            return;
        }

        throw new InvalidOperationException($"Unknown patch mode: {patch.Mode}");
    }

    private static MethodDefinition? ResolveMethod(TypeDefinition type, PatchDefinition patch)
    {
        var candidates = type.Methods.Where(m => m.Name == patch.Method).ToList();
        if (candidates.Count == 0)
            return null;

        if (patch.Overload is null or < 0)
            return candidates[0];

        if (patch.Overload >= candidates.Count)
            throw new InvalidOperationException(
                $"Overload {patch.Overload} out of range for {type.Name}.{patch.Method} ({candidates.Count} overloads)");

        return candidates[patch.Overload.Value];
    }

    private static void ReplaceBody(ModuleDefinition module, MethodDefinition method, List<IlOp> ops)
    {
        method.Body = new MethodBody(method);
        var il = method.Body.GetILProcessor();
        EmitOps(module, il, ops);
    }

    private static void PrefixBody(ModuleDefinition module, MethodDefinition method, List<IlOp> prefixOps)
    {
        var body = method.Body;
        var il = body.GetILProcessor();
        var vanilla = body.Instructions.ToList();

        body.Instructions.Clear();
        body.ExceptionHandlers.Clear();

        var vanillaEntry = il.Create(OpCodes.Nop);
        var skipRet = il.Create(OpCodes.Ret);

        foreach (var op in prefixOps)
        {
            switch (op.Op.ToLowerInvariant())
            {
                case "ldarg.0":
                    il.Append(il.Create(OpCodes.Ldarg_0));
                    break;
                case "ldsfld":
                    il.Append(il.Create(OpCodes.Ldsfld, ResolveField(module, op.Member!)));
                    break;
                case "beq.s":
                    if (!string.Equals(op.Target, "skip_ret", StringComparison.OrdinalIgnoreCase))
                        throw new InvalidOperationException("prefix beq.s target must be skip_ret");
                    il.Append(il.Create(OpCodes.Beq_S, skipRet));
                    break;
                case "br.s":
                    if (!string.Equals(op.Target, "vanilla", StringComparison.OrdinalIgnoreCase))
                        throw new InvalidOperationException("prefix br.s target must be vanilla");
                    il.Append(il.Create(OpCodes.Br_S, vanillaEntry));
                    break;
                case "ret":
                    il.Append(skipRet);
                    break;
                default:
                    throw new InvalidOperationException($"Unsupported prefix IL op: {op.Op}");
            }
        }

        il.Append(vanillaEntry);
        foreach (var ins in vanilla)
            il.Append(ins);
    }

    private static void EmitOps(ModuleDefinition module, ILProcessor il, List<IlOp> ops)
    {
        foreach (var op in ops)
        {
            switch (op.Op.ToLowerInvariant())
            {
                case "ldarg.0":
                    il.Append(il.Create(OpCodes.Ldarg_0));
                    break;
                case "dup":
                    il.Append(il.Create(OpCodes.Dup));
                    break;
                case "ret":
                    il.Append(il.Create(OpCodes.Ret));
                    break;
                case "ldc.i4":
                    il.Append(il.Create(OpCodes.Ldc_I4, op.Value ?? throw new InvalidOperationException("ldc.i4 needs value")));
                    break;
                case "newobj":
                    il.Append(il.Create(OpCodes.Newobj, ResolveMethodRef(module, op.Member!)));
                    break;
                case "callvirt":
                    il.Append(il.Create(OpCodes.Callvirt, ResolveMethodRef(module, op.Member!)));
                    break;
                case "stsfld":
                    il.Append(il.Create(OpCodes.Stsfld, ResolveField(module, op.Member!)));
                    break;
                case "ldsfld":
                    il.Append(il.Create(OpCodes.Ldsfld, ResolveField(module, op.Member!)));
                    break;
                default:
                    throw new InvalidOperationException($"Unsupported IL op: {op.Op}");
            }
        }
    }

    private static MethodReference ResolveMethodRef(ModuleDefinition module, string spec)
    {
        var parts = spec.Split("::", 2, StringSplitOptions.TrimEntries);
        if (parts.Length != 2)
            throw new InvalidOperationException($"Bad method spec: {spec}");

        var typeName = parts[0];
        var methodName = parts[1];

        var type = module.Types.FirstOrDefault(t => t.Name == typeName)
            ?? throw new InvalidOperationException($"Type not found for method: {typeName}");

        if (methodName == ".ctor")
        {
            var ctor = type.Methods.FirstOrDefault(m => m.IsConstructor)
                ?? throw new InvalidOperationException($"No .ctor on {typeName}");
            return module.ImportReference(ctor);
        }

        var method = type.Methods.FirstOrDefault(m => m.Name == methodName)
            ?? throw new InvalidOperationException($"Method not found: {spec}");

        return module.ImportReference(method);
    }

    private static FieldReference ResolveField(ModuleDefinition module, string spec)
    {
        var parts = spec.Split("::", 2, StringSplitOptions.TrimEntries);
        if (parts.Length != 2)
            throw new InvalidOperationException($"Bad field spec: {spec}");

        var typeName = parts[0];
        var fieldName = parts[1];

        var type = module.Types.FirstOrDefault(t => t.Name == typeName)
            ?? throw new InvalidOperationException($"Type not found for field: {typeName}");

        var field = type.Fields.FirstOrDefault(f => f.Name == fieldName)
            ?? throw new InvalidOperationException($"Field not found: {spec}");

        return module.ImportReference(field);
    }
}

internal sealed class PatchDefinition
{
    public string Type { get; set; } = "";
    public string Method { get; set; } = "";
    public int? Overload { get; set; }
    public string Mode { get; set; } = "replace";
    public string? Description { get; set; }
    public List<IlOp>? Body { get; set; }
    public List<IlOp>? Prefix { get; set; }
}

internal sealed class IlOp
{
    public string Op { get; set; } = "";
    public int? Value { get; set; }
    public string? Member { get; set; }

    [JsonPropertyName("target")]
    public string? Target { get; set; }
}
