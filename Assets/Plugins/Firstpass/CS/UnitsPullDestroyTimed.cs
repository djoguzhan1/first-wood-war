using UnityEngine;

public class UnitsPullDestroyTimed : MonoBehaviour
{
	public string uid = string.Empty;

	public float destroyTime = 5f;

	public bool autoDestruct = true;

	public void Start()
	{
		if (autoDestruct)
		{
			destroy(destroyTime);
		}
	}

	private void _destroy()
	{
		UnitsPull.Destroy(uid, base.gameObject);
	}

	public void destroy(float time)
	{
		Invoke("_destroy", time);
	}
}
