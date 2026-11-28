using System;
using UnityEngine;

[Serializable]
public class CameraFollow : MonoBehaviourExt
{
	public Transform cameraTransform;

	public Camera cameraObject;

	public Vector2 centerMap;

	public virtual void Start()
	{
		centerMap.x = transform.position.x;
		centerMap.y = transform.position.z;
	}

	public virtual void LateUpdate()
	{
		float x = cameraTransform.position.x;
		Vector3 position = transform.position;
		float num = (position.x = x);
		Vector3 vector = (transform.position = position);
		float z = cameraTransform.position.z;
		Vector3 position2 = transform.position;
		float num2 = (position2.z = z);
		Vector3 vector3 = (transform.position = position2);
	}
}
