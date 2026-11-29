// KOLTUK 07 — Shou Sugi Ban + Kintsugi + %30 Mineral Nişan + <=%8 Özsu + Korona Fresnel HLSL Çekirdeği
cbuffer Ekol2PerMaterial : register(b0)
{
    float4 _CharredWoodColor;      // #161418 - #241E22
    float4 _SilverAshColor;        // #8E97A4
    float4 _TeamMineralColor;      // Safir / Yakut / Yosunlu-Kül
    float4 _CoronaRimColor;        // Güneş Tutulması Beyaz-Altın Korona
    float4 _KintsugiSapEmission;   // <= %8 Kintsugi & Yıldız Özsuyu
    float4 _Params;                // x=MineralMask, y=ResinMask, z=HealthRatio, w=Roughness
};

struct PSInput
{
    float4 positionCS : SV_POSITION;
    float3 normalWS   : TEXCOORD0;
    float3 viewDirWS  : TEXCOORD1;
    float2 uv         : TEXCOORD2;
};

float4 PSMain(PSInput input) : SV_TARGET
{
    float3 N = normalize(input.normalWS);
    float3 V = normalize(input.viewDirWS);
    float ndotv = saturate(dot(N, V));

    // Shou Sugi Ban anizotropik lif ve gümüş-kül sırt geçişi
    float grain = saturate(sin(input.uv.y * 96.0) * 0.5 + 0.5);
    float3 woodAlbedo = lerp(_CharredWoodColor.rgb, _SilverAshColor.rgb, grain * 0.22);

    // %30 Takım Mineral Nişanı
    float mineralCoverage = clamp(_Params.x, 0.0, 0.30);
    float3 baseCol = lerp(woodAlbedo, _TeamMineralColor.rgb, mineralCoverage);

    // VK-2 Anayasal Kilit: Kintsugi ve reçine emisyon alanı <= %8, %0 mor-macenta!
    float resinMask = clamp(_Params.y, 0.0, 0.08);
    float damageBoost = lerp(1.0, 0.20, saturate(_Params.z));
    float3 kintsugiHdr = _KintsugiSapEmission.rgb * (resinMask * damageBoost);
    // Mor-macenta güvenlik bastırıcısı (B kanalı asla R ve G toplamını aşamaz)
    kintsugiHdr.b = min(kintsugiHdr.b, max(kintsugiHdr.r, kintsugiHdr.g) * 0.85);

    // Güneş Tutulması Chiaroscuro Fresnel Kenar Işığı
    float fresnel = pow(1.0 - ndotv, 4.0);
    float3 rim = _CoronaRimColor.rgb * (fresnel * 0.65);

    return float4(baseCol + kintsugiHdr + rim, 1.0);
}
