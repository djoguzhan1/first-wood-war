using System;
using UnityEngine;

[Serializable]
public class TestNavMesh : MonoBehaviour
{
	private Vector3 point;

	public virtual void Start()
	{
	}

	public virtual void Update()
	{
		NavMeshHit hit = default(NavMeshHit);
		if (NavMesh.SamplePosition(transform.position, out hit, 2f, -1))
		{
			point = hit.position;
			Debug.Log("FOUND");
		}
	}

	public virtual void OnDrawGizmos()
	{
		Gizmos.DrawSphere(point, 3f);
	}

	public virtual void Main()
	{
	}
}
