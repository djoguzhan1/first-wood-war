using System;
using UnityEngine;

[Serializable]
public class CameraBillboard : MonoBehaviourExt
{
	public bool lookAsCamera;

	public CameraBillboardRotation locked;

	public Vector3 plusVector;

	public bool disableAfterStart;

	private bool checkCameraInGame;

	public Transform camTr;

	public Transform thisTr;

	public CameraBillboard()
	{
		plusVector = Vector3.zero;
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLateLoad += OnLateLoad;
		correctRotation();
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLateLoad -= OnLateLoad;
	}

	private void checkSetup()
	{
		if ((bool)App.mainCamera)
		{
			camTr = App.mainCamera.transform;
		}
		thisTr = transform;
	}

	public virtual void OnLateLoad()
	{
		checkSetup();
	}

	public virtual void Awake()
	{
	}

	public virtual void LateUpdate()
	{
		if (!checkCameraInGame)
		{
			correctRotation();
		}
	}

	private void correctRotation()
	{
		if (!thisTr || !camTr)
		{
			checkSetup();
			return;
		}
		Vector3 eulerAngles = thisTr.rotation.eulerAngles;
		if (lookAsCamera)
		{
			Vector3 eulerAngles2 = camTr.rotation.eulerAngles;
			Quaternion rotation = thisTr.rotation;
			Vector3 vector = (rotation.eulerAngles = eulerAngles2);
			Quaternion quaternion = (thisTr.rotation = rotation);
		}
		else
		{
			thisTr.LookAt(camTr);
		}
		Vector3 vector3 = thisTr.rotation.eulerAngles + plusVector;
		Quaternion rotation2 = thisTr.rotation;
		Vector3 vector4 = (rotation2.eulerAngles = vector3);
		Quaternion quaternion3 = (thisTr.rotation = rotation2);
		if (locked.x)
		{
			float x = eulerAngles.x;
			Quaternion rotation3 = thisTr.rotation;
			Vector3 eulerAngles3 = rotation3.eulerAngles;
			float num = (eulerAngles3.x = x);
			Vector3 vector6 = (rotation3.eulerAngles = eulerAngles3);
			Quaternion quaternion5 = (thisTr.rotation = rotation3);
		}
		if (locked.y)
		{
			float y = eulerAngles.y;
			Quaternion rotation4 = thisTr.rotation;
			Vector3 eulerAngles4 = rotation4.eulerAngles;
			float num2 = (eulerAngles4.y = y);
			Vector3 vector8 = (rotation4.eulerAngles = eulerAngles4);
			Quaternion quaternion7 = (thisTr.rotation = rotation4);
		}
		if (locked.z)
		{
			float z = eulerAngles.z;
			Quaternion rotation5 = thisTr.rotation;
			Vector3 eulerAngles5 = rotation5.eulerAngles;
			float num3 = (eulerAngles5.z = z);
			Vector3 vector10 = (rotation5.eulerAngles = eulerAngles5);
			Quaternion quaternion9 = (thisTr.rotation = rotation5);
		}
		if (disableAfterStart)
		{
			enabled = false;
		}
	}
}
