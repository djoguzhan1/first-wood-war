// KOLTUK 07 — VK-3 Yürüyüş Koridoru Luminance <= 0.18 Tavanlı Arazi ve 3.0sn Gümüş-Kül FOW HLSL Çekirdeği
cbuffer Ekol2TerrainParams : register(b0)
{
    float4 _BiomeGroundColor;
    float4 _CorridorBasaltColor;
    float4 _SilverAshFogColor;
    float4 _TerrainMasks; // x=isWalkableCorridor, y=fowVisibility(0..1), z=maxCorridorLum(0.18), w=unused
};

struct PSInput
{
    float4 positionCS : SV_POSITION;
    float2 uv         : TEXCOORD0;
};

float RelativeLuminance(float3 rgb)
{
    return dot(rgb, float3(0.2126, 0.7152, 0.0722));
}

float4 PSMain(PSInput input) : SV_TARGET
{
    float corridorMask = saturate(_TerrainMasks.x);
    float3 col = lerp(_BiomeGroundColor.rgb, _CorridorBasaltColor.rgb, corridorMask);

    // VK-3 Anayasal Kilit: Yürüyüş koridorunda doğrusal parlaklık <= 0.18!
    float maxLum = 0.18;
    float lum = RelativeLuminance(col);
    if (corridorMask > 0.5 && lum > maxLum)
    {
        col *= (maxLum / max(lum, 0.0001));
    }

    // 3.0sn Gümüş-Kül Savaş Sisi (FOW) yumuşak geçişi
    float fowVis = saturate(_TerrainMasks.y);
    float3 finalCol = lerp(_SilverAshFogColor.rgb * 0.35, col, fowVis);
    return float4(finalCol, 1.0);
}
