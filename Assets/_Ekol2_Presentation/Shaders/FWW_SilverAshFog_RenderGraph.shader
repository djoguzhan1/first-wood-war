Shader "FirstWoodWar/Ekol2/SilverAshFog_RenderGraph"
{
    Properties
    {
        _FwwSilverAshFowTex ("Silver Ash FOW Mask", 2D) = "white" {}
        _FogTint ("Silver Ash Tint", Color) = (0.16, 0.17, 0.19, 0.72)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Name "SilverAshFogBlit"
            ZTest Always ZWrite Off Cull Off
            Blend SrcAlpha OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"

            TEXTURE2D(_FwwSilverAshFowTex);
            SAMPLER(sampler_FwwSilverAshFowTex);
            float4 _FogTint;

            half4 Frag(Varyings input) : SV_Target
            {
                half reveal = SAMPLE_TEXTURE2D(_FwwSilverAshFowTex, sampler_FwwSilverAshFowTex, input.texcoord).r;
                half fogAlpha = saturate((1.0h - reveal) * _FogTint.a);
                return half4(_FogTint.rgb, fogAlpha);
            }
            ENDHLSL
        }
    }
}
