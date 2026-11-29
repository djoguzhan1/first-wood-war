using UnityEngine;

public class IphoneCameraSize : MonoBehaviourExt
{
	public float iphoneSize = 1f;

	public void Awake()
	{
		float num = Mathf.Sqrt(Mathf.Pow(Screen.width, 2f) + Mathf.Pow(Screen.height, 2f)) / Screen.dpi;
		if (num <= 6f)
		{
			base.camera.orthographicSize = iphoneSize;
		}
	}
}
