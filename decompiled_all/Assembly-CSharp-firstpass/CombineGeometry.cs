using UnityEngine;

public class CombineGeometry : MonoBehaviourExt
{
	private void Start()
	{
		StaticBatchingUtility.Combine(base.gameObject);
	}
}
