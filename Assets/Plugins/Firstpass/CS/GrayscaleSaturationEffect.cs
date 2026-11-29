using UnityEngine;

[ExecuteInEditMode]
[AddComponentMenu("Image Effects/Saturation Effect")]
public class GrayscaleSaturationEffect : ImageEffectBase
{
	public Texture textureRamp;

	public float rampOffset;

	public float saturation;

	private void OnRenderImage(RenderTexture source, RenderTexture destination)
	{
		if (saturation == 1f)
		{
			base.enabled = false;
			return;
		}
		base.material.SetTexture("_RampTex", textureRamp);
		base.material.SetFloat("_RampOffset", rampOffset);
		base.material.SetFloat("_Sat", saturation);
		Graphics.Blit(source, destination, base.material);
	}
}
