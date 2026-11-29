using System;
using UnityEngine;

[Serializable]
public class moveThisAdvanced : MonoBehaviour
{
	public float translationSpeedX;

	public float translationSpeedY;

	public float translationSpeedZ;

	public float translationSpeedXRnd;

	public float translationSpeedYRnd;

	public float translationSpeedZRnd;

	public float forceX;

	public float forceY;

	public float forceZ;

	public float forceXRnd;

	public float forceYRnd;

	public float forceZRnd;

	public float gravity;

	public float dampening;

	private float dampeningTargetAtNextSecond;

	private float dampeningTime;

	public float speedTreshold;

	private float gravityAdd;

	public moveThisAdvanced()
	{
		translationSpeedY = 1f;
		gravity = -10f;
		dampening = 1f;
		speedTreshold = 0.001f;
	}

	public virtual void Start()
	{
		forceX += UnityEngine.Random.value * forceXRnd - forceXRnd / 2f;
		forceY += UnityEngine.Random.value * forceYRnd - forceYRnd / 2f;
		forceZ += UnityEngine.Random.value * forceZRnd - forceZRnd / 2f;
		translationSpeedX += translationSpeedXRnd * UnityEngine.Random.value - translationSpeedXRnd / 2f;
		translationSpeedY += translationSpeedYRnd * UnityEngine.Random.value - translationSpeedYRnd / 2f;
		translationSpeedZ += translationSpeedZRnd * UnityEngine.Random.value - translationSpeedZRnd / 2f;
	}

	public virtual void Update()
	{
		if (!(Mathf.Abs(translationSpeedX) >= speedTreshold))
		{
			translationSpeedX = 0f;
		}
		if (!(Mathf.Abs(translationSpeedY) >= speedTreshold))
		{
			translationSpeedY = 0f;
		}
		if (!(Mathf.Abs(translationSpeedZ) >= speedTreshold))
		{
			translationSpeedZ = 0f;
		}
		translationSpeedX += Time.deltaTime * forceX;
		translationSpeedY += Time.deltaTime * forceY;
		translationSpeedZ += Time.deltaTime * forceZ;
		dampeningTime += Time.deltaTime;
		dampeningTargetAtNextSecond = translationSpeedX * dampening;
		translationSpeedX = Mathf.Lerp(translationSpeedX, dampeningTargetAtNextSecond, dampeningTime);
		dampeningTargetAtNextSecond = translationSpeedY * dampening;
		translationSpeedY = Mathf.Lerp(translationSpeedY, dampeningTargetAtNextSecond, dampeningTime);
		dampeningTargetAtNextSecond = translationSpeedZ * dampening;
		translationSpeedZ = Mathf.Lerp(translationSpeedZ, dampeningTargetAtNextSecond, dampeningTime);
		transform.Translate(new Vector3(translationSpeedX, translationSpeedY, translationSpeedZ) * Time.deltaTime);
		gravityAdd += gravity * Time.deltaTime;
		transform.Translate(new Vector3(0f, gravityAdd, 0f) * Time.deltaTime, Space.World);
	}

	public virtual void Main()
	{
	}
}
