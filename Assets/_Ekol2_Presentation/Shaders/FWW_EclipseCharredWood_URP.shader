Shader "FirstWoodWar/Ekol2/EclipseCharredWood_URP"
{
    Properties
    {
        _BaseMap ("Shou Sugi Ban Charred Albedo", 2D) = "white" {}
        _CharColor ("Charred Cedar Base", Color) = (0.102, 0.086, 0.106, 1.0)
        _CoronaRimColor ("Solar Eclipse Corona Rim", Color) = (1.0, 0.89, 0.66, 1.0)
        _FactionTint ("Mineral Insignia (30% Cap)", Color) = (0.15, 0.42, 0.78, 1.0)
        _KintsugiSapColor ("Kintsugi White-Gold Sap", Color) = (1.0, 0.78, 0.36, 1.0)
        _SapMaskCap ("Kintsugi Coverage Cap (<= 0.08)", Range(0.0, 0.08)) = 0.06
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
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float2 uv         : TEXCOORD0;
            };

            struct Varyings
            {
                float4 positionHCS : SV_POSITION;
                float3 normalWS    : TEXCOORD0;
                float3 viewDirWS   : TEXCOORD1;
                float2 uv          : TEXCOORD2;
            };

            CBUFFER_START(UnityPerMaterial)
                float4 _CharColor;
                float4 _CoronaRimColor;
                float4 _FactionTint;
                float4 _KintsugiSapColor;
                float  _SapMaskCap;
            CBUFFER_END

            Varyings vert(Attributes IN)
            {
                Varyings OUT;
                VertexPositionInputs posInputs = GetVertexPositionInputs(IN.positionOS.xyz);
                OUT.positionHCS = posInputs.positionCS;
                OUT.normalWS = TransformObjectToWorldNormal(IN.normalOS);
                OUT.viewDirWS = GetWorldSpaceNormalizeViewDir(posInputs.positionWS);
                OUT.uv = IN.uv;
                return OUT;
            }

            half4 frag(Varyings IN) : SV_Target
            {
                float3 N = normalize(IN.normalWS);
                float3 V = normalize(IN.viewDirWS);
                Light mainLight = GetMainLight();
                float ndotl = saturate(dot(N, mainLight.direction));
                float fresnel = pow(1.0 - saturate(dot(N, V)), 3.5);
                float grain = frac(sin(dot(IN.uv * float2(48.0, 6.0), float2(12.9898, 78.233))) * 43758.5453);
                float kintsugiVein = step(1.0 - clamp(_SapMaskCap, 0.0, 0.08), grain);
                float3 baseWood = lerp(_CharColor.rgb, _FactionTint.rgb, 0.28);
                float3 lit = baseWood * (0.25 + 0.75 * ndotl) + _CoronaRimColor.rgb * (fresnel * 0.42);
                lit += _KintsugiSapColor.rgb * (kintsugiVein * 0.85);
                return half4(lit, 1.0);
            }
            ENDHLSL
        }
    }
}
