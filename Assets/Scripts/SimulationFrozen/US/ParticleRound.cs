using System;
using UnityEngine;

[Serializable]
public class ParticleRound : MonoBehaviourExt
{
	private bool start;

	private Transform tr;

	private float angle;

	private float positionTime;

	private float speed;

	private float startY;

	private float endY;

	private ParticleSystem ps;

	public virtual void Start()
	{
		emit(20f, 1f);
	}

	private void emit(float size, float time)
	{
		tr = transform;
		angle = 0f;
		speed = time;
		positionTime = 0f;
		startY = tr.position.y;
		endY = tr.position.y + size;
		ps = (ParticleSystem)GetComponent(typeof(ParticleSystem));
		ps.Play();
		start = true;
	}

	public virtual void Update()
	{
		if (start)
		{
			angle += 1f;
			tr.Rotate(0f, angle, 0f);
			positionTime += Time.deltaTime / speed;
			float y = Mathf.Lerp(startY, endY, positionTime);
			Vector3 position = tr.position;
			float num = (position.y = y);
			Vector3 vector = (tr.position = position);
			if (!(positionTime < 1f))
			{
				ps.Stop();
				start = false;
				UnityEngine.Object.Destroy(gameObject.transform.parent.gameObject);
			}
		}
	}
}
