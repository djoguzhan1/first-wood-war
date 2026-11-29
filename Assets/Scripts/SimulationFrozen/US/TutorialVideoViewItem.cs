using System;
using UnityEngine;

[Serializable]
public class TutorialVideoViewItem : MonoBehaviourExt
{
	[NonSerialized]
	public static string currentTag;

	public string tagItem;

	private Transform obj;

	public virtual void Show(Transform tr)
	{
		obj = tr;
		currentTag = tagItem;
	}

	public virtual void Update()
	{
		if (!(App.mainCameraMovement == null) && !App.mainCameraMovement.controlActive && !(currentTag != tagItem))
		{
			App.mainCameraMovement.transform.position = transform.position;
			App.mainCameraMovement.transform.LookAt(obj);
		}
	}

	public virtual void OnDrawGizmos()
	{
		Gizmos.DrawSphere(transform.position, 1f);
	}
}
