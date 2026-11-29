using System;

[Serializable]
public class CameraNearDevice : MonoBehaviourExt
{
	public virtual void Start()
	{
		if (camera != null)
		{
			camera.near = 10f;
		}
	}
}
