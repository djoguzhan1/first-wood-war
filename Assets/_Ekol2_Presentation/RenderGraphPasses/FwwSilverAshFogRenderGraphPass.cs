// KOLTUK 07 — Unity 6000.0 LTS URP RenderGraph (RecordRenderGraph + RTHandle) Uyumlu Gümüş-Kül Savaş Sisi Geçişi
// Kaynak Referans: https://docs.unity3d.com/6000.0/Documentation/Manual/urp/render-graph.html
using UnityEngine;
using FirstWoodWar.Ekol2.Contracts;

#if UNITY_6000_0_OR_NEWER
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

namespace FirstWoodWar.Ekol2.RenderGraphPasses
{
    public sealed class FwwSilverAshFogRenderGraphPass : ScriptableRenderPass
    {
        private sealed class PassData
        {
            public Material FogMaterial;
            public TextureHandle SourceColor;
        }

        private readonly Material _fogMaterial;

        public FwwSilverAshFogRenderGraphPass(Material fogMaterial)
        {
            _fogMaterial = fogMaterial;
            renderPassEvent = RenderPassEvent.AfterRenderingOpaques;
        }

        public override void RecordRenderGraph(RenderGraph renderGraph, ContextContainer frameData)
        {
            if (_fogMaterial == null) return;
            UniversalResourceData resourceData = frameData.Get<UniversalResourceData>();
            if (resourceData.isActiveTargetBackBuffer) return;

            using (var builder = renderGraph.AddRasterRenderPass<PassData>("FWW_Ekol2_SilverAshFogPass", out var passData))
            {
                passData.FogMaterial = _fogMaterial;
                passData.SourceColor = resourceData.activeColorTexture;
                builder.SetRenderAttachment(resourceData.activeColorTexture, 0, AccessFlags.ReadWrite);
                builder.SetRenderFunc((PassData data, RasterGraphContext ctx) =>
                {
                    Blitter.BlitTexture(ctx.cmd, Vector2.one, data.FogMaterial, 0);
                });
            }
        }
    }

    [Ekol2Module("Organ_I_RenderGraph", 7, 5)]
    public sealed class FwwSilverAshFogRenderGraphFeatureDescriptor : IEkol2PresentationModule
    {
        public string ModuleName { get { return "OrganI_Seat07_URP_RenderGraph_SilverAshFog"; } }

        public void InitializeReadOnly()
        {
            Shader.SetGlobalFloat("_FwwSilverAshRevealHoldSeconds", 3.0f);
            Shader.SetGlobalFloat("_FwwMaxWalkableLuminance", 0.18f);
        }
    }
}
#else
namespace FirstWoodWar.Ekol2.RenderGraphPasses
{
    [Ekol2Module("Organ_I_RenderGraph", 7, 5)]
    public sealed class FwwSilverAshFogRenderGraphFeatureDescriptor : IEkol2PresentationModule
    {
        public string ModuleName { get { return "OrganI_Seat07_URP_RenderGraph_SilverAshFog"; } }

        public void InitializeReadOnly()
        {
            Shader.SetGlobalFloat("_FwwSilverAshRevealHoldSeconds", 3.0f);
            Shader.SetGlobalFloat("_FwwMaxWalkableLuminance", 0.18f);
        }
    }
}
#endif
