Shader "FirstWoodWar/Ekol2/GroundedTerrainReadability_URP"
{
    Properties
    {
        _BasaltCorridorColor ("Walkable Basalt Floor (Lum <= 0.18)", Color) = (0.11, 0.105, 0.115, 1.0)
        _RegionalBiomeTint ("80% Authentic Regional Biome Tint", Color) = (0.24, 0.27, 0.20, 1.0)
        _CorridorMask ("Corridor Mask", Range(0.0, 1.0)) = 0.5
        _MaxCorridorLuminance ("Max Walkable Luminance", Range(0.05, 0.18)) = 0.16
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float2 uv         : TEXCOORD0;
            };
            struct Varyings
            {
                float4 positionHCS : SV_POSITION;
                float2 uv          : TEXCOORD0;
            };

            CBUFFER_START(UnityPerMaterial)
                float4 _BasaltCorridorColor;
                float4 _RegionalBiomeTint;
                float  _CorridorMask;
                float  _MaxCorridorLuminance;
            CBUFFER_END

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                OUT.positionHCS = TransformObjectToHClip(IN.positionOS.xyz);
                OUT.uv = IN.uv;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float3 col = lerp(_RegionalBiomeTint.rgb, _BasaltCorridorColor.rgb, saturate(_CorridorMask));
                float lum = dot(col, float3(0.2126, 0.7152, 0.0722));
                if (_CorridorMask > 0.5 && lum > _MaxCorridorLuminance)
                {
                    col *= (_MaxCorridorLuminance / max(lum, 0.0001));
                }
                return half4(col, 1.0);
            }
            ENDHLSL
        }
    }
}
