using UnityEngine;

public class TexturePacker : MonoBehaviour
{
	public Texture2D packedTexture;

	public string shaderType = "Diffuse";

	public int textureSize = 1024;

	private void Start()
	{
		Material material = new Material(Shader.Find(shaderType));
		Component[] componentsInChildren = GetComponentsInChildren<MeshFilter>();
		Texture2D[] array = new Texture2D[componentsInChildren.Length];
		for (int i = 0; i < componentsInChildren.Length; i++)
		{
			array[i] = (Texture2D)componentsInChildren[i].gameObject.renderer.material.mainTexture;
		}
		packedTexture = new Texture2D(textureSize, textureSize);
		Rect[] array2 = packedTexture.PackTextures(array, 0, textureSize);
		material.mainTexture = packedTexture;
		for (int j = 0; j < componentsInChildren.Length; j++)
		{
			componentsInChildren[j].gameObject.renderer.material = material;
			Vector2[] uv = ((MeshFilter)componentsInChildren[j]).mesh.uv;
			Vector2[] array3 = new Vector2[uv.Length];
			for (int k = 0; k < uv.Length; k++)
			{
				ref Vector2 reference = ref array3[k];
				reference = new Vector2(uv[k].x * array2[j].width + array2[j].x, uv[k].y * array2[j].height + array2[j].y);
				((MeshFilter)componentsInChildren[j]).mesh.uv = array3;
			}
		}
	}
}
