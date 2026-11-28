using UnityEngine;

[ExecuteInEditMode]
[RequireComponent(typeof(Camera))]
public class EnableDepthTexture : MonoBehaviour
{
	public bool EnableInEditor = true;

	private void OnEnable()
	{
		base.camera.depthTextureMode = DepthTextureMode.Depth;
	}

	private void OnDisable()
	{
		base.camera.depthTextureMode = DepthTextureMode.None;
	}

	private void Update()
	{
	}
}
